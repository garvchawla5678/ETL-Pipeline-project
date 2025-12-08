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

st.set_page_config(page_title="Phone Details", layout="wide")
st.header("🔍 Phone Details Explorer")
st.markdown("**Pick a phone to see full specs + similar recommendations**")

conn = get_connection()
cursor = conn.cursor()

where, params = get_filters(cursor)

phone_query = f"SELECT DISTINCT name FROM smartphones {where} ORDER BY name "
phone_data = run_query(cursor, phone_query, params)
phone_names =[row[0] for row in phone_data]

if phone_names:
    phone = st.selectbox("Phone Name", phone_names)
    st.write("Here if any data is 0 that means it's data is not available in the database yet")

    detail_query = f'''
        SELECT name, brand, price, "spec-score", ram, "battery_in_mAh",
               COALESCE(main_camera_mp,0) as main_camera_mp, display_inches, COALESCE(processor_freq_ghz,0) as processor_freq_ghz, ppi, display_refresh_rate
        FROM smartphones
        {where} AND name = %s
    '''

    detail_params = params + [phone]

    result = run_query(cursor, detail_query, detail_params)

    if result:
        selected = result[0]
        with st.expander(f"📋 Full Specs: {selected[0]} ({selected[1]})", expanded=True):
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Price", f"₹{selected[2]:,.0f}")
                st.metric("Spec Score", f"{selected[3]}")
                st.metric("RAM", f"{selected[4]} GB")
                st.metric("Battery", f"{selected[5]} mAh")
            with col2:
                st.metric("Main Camera", f"{selected[6]} MP")
                st.metric("Display", f"{selected[7]}\"")
                st.metric("Processor Freq", f"{selected[8]} GHz")
                st.metric("PPI", f"{selected[9]}")
                st.metric("Refresh Rate", f"{selected[10]} Hz")

    st.subheader("Spec Balance Radar")
    max_sql = f"""SELECT MAX(ram) as max_ram,
                    MAX(COALESCE(main_camera_mp,0)) as max_camera,
                    MAX("battery_in_mAh") as max_battery,
                    MAX(COALESCE(processor_freq_ghz,0)) as max_freq,
                    MAX(ppi) as max_ppi
                    FROM smartphones {where} """
    max_data = run_query(cursor, max_sql, params)
    selected = result[0]
    if max_data:
        max_row = max_data[0]
        norm_ram = (selected[4] / max_row[0] * 100) if max_row[0] > 0 else 0
        norm_camera = (selected[6] / max_row[1] * 100) if max_row[1] > 0 else 0
        norm_battery = (selected[5] / max_row[2] * 100) if max_row[2] > 0 else 0
        norm_freq = (selected[8] / max_row[3] * 100) if max_row[3] > 0 else 0
        norm_ppi = (selected[9] / max_row[4] * 100) if max_row[4] > 0 else 0

        radar_df = pd.DataFrame({
            'Spec': ['RAM', 'Camera', 'Battery', 'Freq', 'PPI'],
            'Selected': [norm_ram, norm_camera, norm_battery, norm_freq, norm_ppi]
        })

        fig_radar = go.Figure()
        fig_radar.add_trace(go.Scatterpolar(
            r=radar_df['Selected'],
            theta=radar_df['Spec'],
            fill='toself',
            name=f'{selected[0]}',
            line_color='blue'
        ))
        fig_radar.update_layout(
            polar=dict(radialaxis=dict(visible=True, range=[0, 100])),
            showlegend=True,
            title="Normalized Specs (vs Filtered Max; Higher = Better)",
            height=400,
            transition={'duration': 500, 'easing': 'cubic-in-out'}
        )
        st.plotly_chart(fig_radar, use_container_width=True)
    else:
        st.warning("No data for radar normalization")

    st.subheader("Rank vs Filtered Dataset")
    stats_sql = f"""SELECT AVG(ram) as avg_ram,
                            PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY ram) as med_ram,
                    PERCENTILE_CONT(0.75) WITHIN
                    GROUP (ORDER BY ram) as p75_ram,
                            AVG (COALESCE(main_camera_mp,0)) as avg_camera, PERCENTILE_CONT(0.75) WITHIN
                    GROUP (ORDER BY COALESCE(main_camera_mp,0)) as p75_camera,
                        AVG ("battery_in_mAh") as avg_battery, PERCENTILE_CONT(0.75) WITHIN
                    GROUP (ORDER BY "battery_in_mAh") as p75_battery,
                        AVG (COALESCE(processor_freq_ghz,0)) as avg_freq, PERCENTILE_CONT(0.75) WITHIN
                    GROUP (ORDER BY COALESCE(processor_freq_ghz,0)) as p75_freq
                    FROM smartphones {where}
                        """
    stats_data = run_query(cursor, stats_sql, params)
    if stats_data:
        stats = stats_data[0]
        col_m1, col_m2 = st.columns(2)
        with col_m1:
            ram_val = selected[4] or 0
            ram_delta = 1 if ram_val > stats[1] else (0.5 if ram_val > stats[0] else -1)
            ram_text = "top-tier (above 75th)" if ram_val > stats[1] else "above avg" if ram_val > stats[
                0] else "below avg"
            st.metric("RAM (GB)", f"{ram_val}", delta=ram_text, delta_color="normal" if ram_delta < 0 else "inverse")
            st.caption(f"vs {stats[0]:.1f} avg")

        with col_m2:
            cam_val = selected[6] or 0
            cam_delta = 1 if cam_val > stats[3] else (0.5 if cam_val > stats[2] else -1)
            cam_text = "top-tier (above 75th)" if cam_val > stats[3] else "above avg" if cam_val > stats[
                2] else "below avg"
            st.metric("Main Camera (MP)", f"{cam_val}", delta=cam_text,
                      delta_color="normal" if cam_delta < 0 else "inverse")
            st.caption(f"vs {stats[2]:.0f} avg")

        col_m3, col_m4 = st.columns(2)
        with col_m3:
            batt_val = selected[5] or 0
            batt_delta = 1 if batt_val > stats[5] else (0.5 if batt_val > stats[4] else -1)
            batt_text = "endurance king (above 75th)" if batt_val > stats[5] else "solid avg" if batt_val > stats[
                4] else "below avg"
            st.metric("Battery (mAh)", f"{batt_val}", delta=batt_text,
                      delta_color="normal" if batt_delta < 0 else "inverse")
            st.caption(f"vs {stats[4]:.0f} avg")

        with col_m4:
            freq_val = selected[8] or 0
            freq_delta = 1 if freq_val > stats[7] else (0.5 if freq_val > stats[6] else -1)
            freq_text = "speed demon (above 75th)" if freq_val > stats[7] else "balanced" if freq_val > stats[
                6] else "below avg"
            st.metric("Processor Freq (GHz)", f"{freq_val}", delta=freq_text,
                      delta_color="normal" if freq_delta < 0 else "inverse")
            st.caption(f"vs {stats[6]:.2f} avg")

    st.subheader("Similar Phones (Same Brand, ±10% Price)")
    sim_values = [selected[1], selected[2] * 0.9, selected[2] * 1.1]
    sim_sql = f"""  SELECT name, price, "spec-score"
                      FROM smartphones
                      WHERE brand = %s
                      AND price BETWEEN %s AND %s
                      ORDER BY "spec-score" DESC LIMIT 5
                      """
    sim_data = run_query(cursor, sim_sql, sim_values)
    if sim_data:
        sim_df = pd.DataFrame(sim_data, columns=['Name', 'Price (₹)', 'Spec Score'])
        sim_df_display = sim_df.copy()
        sim_df_display['Price (₹)'] = sim_df_display['Price (₹)'].apply(lambda x: f"₹{x:,.0f}")
        st.dataframe(sim_df_display, use_container_width=True, hide_index=True)
        download_csv_button(sim_df, "similar_phones.csv", "📥 Download Similar Phones")