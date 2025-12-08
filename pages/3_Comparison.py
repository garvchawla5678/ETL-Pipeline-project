import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))
from utils.db_utils import get_connection, run_query, get_filters, download_csv_button

conn = get_connection()
cursor = conn.cursor()

st.set_page_config(page_title="Comparisons", layout="wide")
st.header("⚖️ Compare Phones & Brands")
st.markdown("**Side-by-side specs to find your perfect match**")

conn = get_connection()
cursor = conn.cursor()

where, params = get_filters(cursor)

mode = st.radio("Compare Mode", ["Specific Phones", "Brands"])

if mode == "Specific Phones":
    phone_sql = f"SELECT DISTINCT name FROM smartphones {where} ORDER BY name"
    phone_data = run_query(cursor, phone_sql, params)
    phone_names = [row[0] for row in phone_data] if phone_data else []

    selected_phones = st.multiselect("Pick Phones (Max 5)", phone_names, max_selections=5)

    if selected_phones:
        phone_params = params + [tuple(selected_phones)]
        phone_cond = where + " AND name IN %s"
        comp_sql = f"""SELECT name,
                        price,
                        "spec-score",
                        ram,
                        COALESCE(main_camera_mp, 0) as main_camera_mp,
                        COALESCE("battery_in_mAh", 0) as battery_in_mAh,
                        COALESCE(processor_freq_ghz, 0) as processor_freq_ghz
                        FROM smartphones {phone_cond}
                           """
        comp_data = run_query(cursor, comp_sql,phone_params)

        if comp_data:
            comp_df = pd.DataFrame(comp_data, columns=['Name', 'Price', 'Spec Score', 'RAM', 'Camera MP', 'Battery mAh',
                                                       'Freq GHz'])

            st.subheader("Spec Trade-offs (Drag lines to filter)")
            comp_df["Name_encoded"] = comp_df["Name"].astype("category").cat.codes

            fig_parallel = px.parallel_coordinates(
                comp_df,
                dimensions=['RAM', 'Camera MP', 'Battery mAh', 'Spec Score'],
                color='Name_encoded',
                color_continuous_scale='viridis',
                title="Compare Specs Across Phones"
            )
            fig_parallel.update_layout(transition={'duration': 500, 'easing': 'cubic-in-out'})

            st.plotly_chart(fig_parallel)

            name_map = dict(enumerate(comp_df["Name"].astype("category").cat.categories))
            st.write("### Legend: Phone → Color Value")
            st.json(name_map)

            st.subheader("Phone Specs Breakdown")
            
            st.subheader("Detailed Comparison")
            st.dataframe(comp_df, use_container_width=True, hide_index=True)
            download_csv_button(comp_df, "phone_comparison.csv", "📥 Download Comparison Data")
        else:
            st.warning("No data for selected phones")
else:
    brand_sql = f"SELECT DISTINCT brand FROM smartphones {where} ORDER BY brand"
    brand_data = run_query(cursor, brand_sql, params)
    avail_brands = [row[0] for row in brand_data] if brand_data else []

    selected_brands = st.multiselect("Pick Brands (Max 4)", avail_brands, max_selections=4)

    if selected_brands:
        brand_params = params + [tuple(selected_brands)]
        brand_cond = where + " AND brand IN %s"
        agg_sql = f"""SELECT brand,
                        ROUND(AVG(price), 0) as avg_price,
                        ROUND(AVG("spec-score"), 1) as avg_spec,
                        COUNT(*) as models,
                        ROUND(AVG(ram), 1) as avg_ram,
                        AVG(COALESCE(main_camera_mp, 0)) as avg_camera
                        FROM smartphones {brand_cond}
                        GROUP BY brand
                        ORDER BY avg_price DESC
                          """
        agg_data = run_query(cursor, agg_sql, brand_params)

        if agg_data:
            agg_df = pd.DataFrame(agg_data,
                                  columns=['Brand', 'Avg Price', 'Avg Spec', 'Models', 'Avg RAM', 'Avg Camera'])

            st.subheader("Brand Averages (Price vs Spec)")

            agg_df['Price (in K)'] = agg_df['Avg Price'] / 1000
            
            fig = go.Figure()

            fig.add_trace(go.Bar(
                name='Price (in K)',
                x=agg_df['Brand'],
                y=agg_df['Price (in K)'],
                marker_color='#636EFA'
            ))

            fig.add_trace(go.Bar(
                name='Avg Spec',
                x=agg_df['Brand'],
                y=agg_df['Avg Spec'],
                marker_color='#00CC96'
            ))
            
            fig.update_layout(
                barmode='group',
                height=400,
                xaxis_title='Brand',
                yaxis_title='Score',
                xaxis={'categoryorder': 'array', 'categoryarray': agg_df['Brand'].tolist()},
                transition={'duration': 500, 'easing': 'cubic-in-out'},
                legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='center', x=0.5)
            )

            st.plotly_chart(fig, use_container_width=True)

            st.subheader("Brand Metrics Breakdown")

            sunburst_data = []
            for _, row in agg_df.iterrows():
                brand_name = row['Brand']
                sunburst_data.extend([
                    {'Brand': brand_name, 'Category': 'Avg Price', 'Metric': f"₹{row['Avg Price']:,.0f}", 'Value': row['Avg Price']},
                    {'Brand': brand_name, 'Category': 'Avg Spec', 'Metric': f"{row['Avg Spec']}", 'Value': row['Avg Spec'] * 1000},
                    {'Brand': brand_name, 'Category': 'Models', 'Metric': f"{row['Models']} phones", 'Value': row['Models'] * 5000},
                    {'Brand': brand_name, 'Category': 'Avg RAM', 'Metric': f"{row['Avg RAM']}GB", 'Value': row['Avg RAM'] * 1000},
                    {'Brand': brand_name, 'Category': 'Avg Camera', 'Metric': f"{row['Avg Camera']:.0f}MP", 'Value': row['Avg Camera'] * 100}
                ])
            
            sunburst_df = pd.DataFrame(sunburst_data)
            
            fig_sunburst = px.sunburst(
                sunburst_df,
                path=['Brand', 'Category', 'Metric'],
                values='Value',
                color='Category',
                height=600,
                color_discrete_sequence=px.colors.qualitative.Pastel
            )
            
            fig_sunburst.update_traces(textinfo='label+percent parent')
            fig_sunburst.update_layout(transition={'duration': 500, 'easing': 'cubic-in-out'})
            
            st.plotly_chart(fig_sunburst, use_container_width=True)

            st.subheader("Brand Summary Table")
            st.dataframe(agg_df, use_container_width=True, hide_index=True)
            download_csv_button(agg_df, "brand_summary.csv", "📥 Download Brand Summary")
        else:
            st.warning("No data for selected brands")