# ETL-Pipeline-project: Smartphone Insights Hub


An end-to-end ETL pipeline + interactive Streamlit dashboard for analyzing 958 smartphones (price, specs, trends). Built with Supabase, SQL queries, and Plotly visualizations.
## 📊 Dataset: https://www.kaggle.com/datasets/garvchawla78/cleaned-smartphone-specs-dataset-2025-958-phones/data

## Demo

![App Demo](Smartphone-Insights-Hub.gif)

## 🎯 Key Features

- **ETL Pipeline:** Raw CSV → Pandas cleaning → Cleaned CSV → Supabase load.
- **Interactive Dashboard:** 4 pages—Home metrics, EDA trends (scatters/heatmaps), phone details (radar charts), comparisons (parallel coords).
- **SQL-First:** All filters/vizes via Postgres queries (local/RDS/Supabase compatible).


## 🏗️ Architecture

![Architecture Diagram](Supabase-workflow.png)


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
├── Supabase-workflow.png
├── Smartphone-Insights-Hub.gif
├── .gitignore     
├── requirements.txt       
├── .env.example                       
└── README.md             
```

## 🚀 Quick Start (Supabase-free Branch)

1. **Prerequisites:**
- Supabse account.
- Python 3.9+, Git.

2. **Setup Supabase:**
- Create a new project.
- Upload cleaned CSV file on it.
- Note down host,password for connection.
- Change these in .env file.

3. **Local Run:**
```bash
git clone https://github.com/garvchawla5678/ETL-Pipeline-project.git
cd ETL-Pipeline-project
cp .env.example .env  # Update with supabase creds
pip install -r requirements.txt
streamlit run app.py
```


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
