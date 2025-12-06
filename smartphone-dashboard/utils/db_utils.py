import streamlit as st
import psycopg2
from dotenv import load_dotenv
import os

load_dotenv()


@st.cache_resource
def get_connection():
    return psycopg2.connect(
        host='localhost',
        user='postgres',
        password='g@Rvv#78*1234',
        port='5432',
        database='phones_local'
    )


def run_query(cursor, query_obj, params=None):
    try:
        if params is not None:
            cursor.execute(query_obj, params)
        else:
            cursor.execute(query_obj)
        return cursor.fetchall()
    except Exception as e:
        st.error(f"Query error: {e}")
        return []


def get_filters(cursor):
    st.sidebar.header("🔍 Filters")
    
    cursor.execute("SELECT DISTINCT brand FROM phones ORDER BY brand")
    brand_list = [row[0] for row in cursor.fetchall()]
    brands = st.sidebar.multiselect("Brands", brand_list)

    price_min, price_max = st.sidebar.slider("Price (₹)", 3000, 250000, (3000, 80000))
    has_5g = st.sidebar.checkbox("5G Only", value=False)
    min_ram = st.sidebar.select_slider("Min RAM (GB)", options=[4, 6, 8, 12], value=6)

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
    
    return where, params


def download_csv_button(df, filename, button_label="Download CSV"):
    csv = df.to_csv(index=False).encode('utf-8')
    st.download_button(
        label=button_label,
        data=csv,
        file_name=filename,
        mime='text/csv',
    )
