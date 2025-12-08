import streamlit as st
import pandas as pd
import plotly.express as px
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent))
from utils.db_utils import get_connection, run_query, download_csv_button


st.set_page_config(page_title="Smartphone Insights Hub", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
    .main-header { font-size: 3rem; color: #1f77b4; }
    .metric-container { background-color: #f0f2f6; padding: 1rem; border-radius: 0.5rem; }
</style>
""", unsafe_allow_html=True)

st.markdown('<h1 class="main-header">📱 Smartphone Insights Hub</h1>', unsafe_allow_html=True)
st.caption("*Powered by your ETL pipeline: AWS S3 → Lambda → Postgres. Insights from 958 phones (Dec 2025 data).*")

try:
    conn = get_connection()
    cursor = conn.cursor()

    st.sidebar.header("🔍 Filters")
    cursor.execute("SELECT DISTINCT brand FROM smartphones ORDER BY brand")
    brand_list = [row[0] for row in cursor.fetchall()]
    brands = st.sidebar.multiselect("Brands", brand_list)

    price_min, price_max = st.sidebar.slider("Price (₹)", 3000, 250000, (3000, 50000))
    has_5g = st.sidebar.checkbox("5G Only", value=False)
    min_ram = st.sidebar.select_slider("Min RAM (GB)", options=[4, 6, 8, 12], value=8)

    where_conditions = []
    params = []

    where_conditions.append("price BETWEEN %s AND %s")
    params.extend([price_min, price_max])

    where_conditions.append("ram >= %s")
    params.append(min_ram)

    if brands:
        where_conditions.append("brand IN %s")
        params.append(tuple(brands))

    if has_5g:
        where_conditions.append("has_5g = TRUE")

    where = "WHERE " + " AND ".join(where_conditions)

    with st.spinner("Loading metrics..."):
        count_query = f"SELECT COUNT(*) FROM smartphones {where}"
        count_results = run_query(cursor, count_query, params)
        total = count_results[0][0] if count_results else 0

    metrics_query = f"""
    SELECT 
        ROUND(AVG(price), 2) AS avg_price, 
        PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY price) AS median_price,
        ROUND(AVG("spec-score"), 2) AS avg_spec, 
        MAX("spec-score") AS max_spec,
        ROUND(AVG(has_5g::int), 2) * 100 AS has_5g_pct
    FROM smartphones {where}
    """
    metrics_results = run_query(cursor, metrics_query, params)
    if metrics_results:
        m = metrics_results[0]
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total Models", total, delta="Filtered from 958")
        col2.metric("Avg Price", f"₹{m[0]}", delta=f"vs median ₹{m[1]}")
        col3.metric("Avg Spec Score", f"{m[2]}", delta=f"Max: {m[3]}")
        col4.metric("5G Adoption", f"{m[4]}%", delta="+23K premium avg")

    st.subheader("🧠 Quick Insights at a Glance")
    col_g1, col_g2 = st.columns(2)

    with col_g1:
        hist_query = f"SELECT price FROM smartphones {where} ORDER BY RANDOM() LIMIT 500"
        hist_results = run_query(cursor, hist_query, params)
        if hist_results:
            hist_df = pd.DataFrame(hist_results, columns=['price'])
            fig_hist = px.histogram(hist_df, x='price', nbins=20, title="Price Distribution",
                                    labels={'price': 'Price (₹)'}, color_discrete_sequence=['#1f77b4'])
            fig_hist.update_layout(height=300, bargap=0.1, showlegend=False,
                                   transition={'duration': 500, 'easing': 'cubic-in-out'})
            st.plotly_chart(fig_hist, use_container_width=True)

    with col_g2:
        brand_query = f"SELECT brand, COUNT(*) as count FROM smartphones {where} GROUP BY brand ORDER BY count DESC LIMIT 8"
        brand_results = run_query(cursor, brand_query, params)
        if brand_results:
            brand_df = pd.DataFrame(brand_results, columns=['brand', 'count'])
            fig_brand = px.pie(brand_df, values='count', names='brand', title="Brand Share",
                               hole=0.4, color_discrete_sequence=px.colors.qualitative.Set3)
            fig_brand.update_layout(height=300, showlegend=True,
                                    transition={'duration': 500, 'easing': 'cubic-in-out'})
            fig_brand.update_traces(textposition='inside', textinfo='percent+label')
            st.plotly_chart(fig_brand, use_container_width=True)


    st.subheader("🏆 Top 20 Phones After Filtering (Spec-Score Desc, Price Asc)")
    table_query = f"""
    SELECT "name", price, "spec-score", processor_name, display_inches, ppi, 
           display_refresh_rate, main_camera_mp 
    FROM smartphones {where} 
    ORDER BY "spec-score" DESC, price ASC LIMIT 20
    """
    table_results = run_query(cursor, table_query, params)
    if table_results:
        df_data = {
            "Name": [row[0] for row in table_results],
            "Price": [f"₹{row[1]:,.0f}" for row in table_results],
            "Spec Score": [row[2] for row in table_results],
            "Processor": [row[3] for row in table_results],
            "Display (in)": [row[4] for row in table_results],
            "PPI": [row[5] for row in table_results],
            "Refresh Rate": [row[6] for row in table_results],
            "Main Camera (MP)": [row[7] for row in table_results]
        }
        df = pd.DataFrame(df_data)
        st.dataframe(df, use_container_width=True, hide_index=True)
        download_csv_button(df, "top_20_phones.csv", "📥 Download Top 20 Phones")


except Exception as e:
    st.error(f"Connection error: {e}")
    st.stop()