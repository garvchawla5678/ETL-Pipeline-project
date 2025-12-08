# ETL-Pipeline-project: Smartphone Insights Hub


An end-to-end ETL pipeline + interactive Streamlit dashboard for analyzing 958 smartphones (price, specs, trends). Built with SQL queries and Plotly visualizations.

## 📊 Dataset: https://www.kaggle.com/datasets/garvchawla78/cleaned-smartphone-specs-dataset-2025-958-phones/data

## APP Demo

![App Demo](Smartphone-Insights-Hub.gif)

## 🎯 Key Features

- **Interactive Dashboard:** 4 pages—Home metrics, EDA trends (scatters/heatmaps), phone details (radar charts), comparisons (parallel coords).
- **SQL-First:** All filters/vizes via Postgres queries (local/RDS/Supabase compatible).




## 📦 Repo Structure

```bash
ETL-Pipeline-project/
├── app.py                 
├── pages/
│   ├── 1_Explore_Trends.py  
│   ├── 2_Phone_Details.py   
│   ├── 3_Comparisons.py         
│── utils/
│   ├── db_utils.py
│   ├── __init__.py
├── Smartphone-Insights-Hub.gif
├── .gitignore
├── cleaned_3.csv     
├── requirements.txt       
├── .env.example                       
└── README.md  
```

## 🚀 Quick Start (Supabase-free Branch)

1. **Prerequisites:**
- Docker.
- Python 3.9+, Git.

2. **Setup:**
   1. **Run:**
   ```bash
   docker run --name local-postgres -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=phones_local -p 5432:5432 -d postgres:15
    ```
   2. **Import CSV:**
    ```bash
   psql -h localhost -U postgres -d phones_local` → `\copy smartphones FROM 'cleaned_3.csv' CSV HEADER
   ```
   (Create table first if needed)
   3. **Copy** `.env.example` to `.env`, run `streamlit run app.py`.

## 🌿 Branches for Flexibility

- **main** (this): AWS RDS (cloud production—your current setup).
- **supabase-free:** Free hosted DB (Supabase, no costs).
- **local-setup:** Offline CSV + Docker Postgres (easy local run).

## 📊 Tech Stack
- **Backend:** Python, Pandas (cleaning), psycopg2 (SQL).
- **DB:** Postgres (local/RDS/Supabase).
- **Frontend:** Streamlit (multi-page), Plotly (interactive vizes: scatter, radar, parallel, sunburst).
- **Cloud:** AWS (S3/Lambda/RDS), Supabase (free alt).

## 🔍 Insights Gallery
- **Price vs Spec:** 0.54 corr—premiums pack power.
- **5G Premium:** +₹23K avg uplift.
- **Brand Value:** Xiaomi = budget king (low price, solid specs).

## 📄 License
MIT License—free to use/fork.
