
# ETL-Pipeline-project: Smartphone Insights Hub


An end-to-end ETL pipeline + interactive Streamlit dashboard for analyzing 958 smartphones (price, specs, trends). Built with AWS (S3 storage, Lambda triggers, RDS Postgres), SQL queries, and Plotly visualizations.

## 📊 Dataset: https://www.kaggle.com/datasets/garvchawla78/cleaned-smartphone-specs-dataset-2025-958-phones/data

## Demo

![App Demo](Smartphone-Insights-Hub.gif)

## 🎯 Key Features

- **ETL Pipeline:** Raw CSV → S3 → Pandas cleaning → Lambda auto-update → RDS load (free tier).
- **Interactive Dashboard:** 4 pages—Home metrics, EDA trends (scatters/heatmaps), phone details (radar charts), comparisons (parallel coords).
- **SQL-First:** All filters/vizes via Postgres queries (local/RDS/Supabase compatible).
- **Scalable:** Handles updates (new CSV to S3 → auto-refresh).


## 🏗️ Architecture

![Architecture Diagram](AWS-RDS-workflow.png)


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
├── AWS-RDS workflow.drawio (1).png
├── Smartphone-Insights-Hub.gif
├── s3_local_code.py
├── s3_cleaned_upload.py
├── load_to_rds.py
├── .gitignore     
├── requirements.txt       
├── .env.example                       
└── README.md             
```

## 🚀 Quick Start (AWS RDS - Main Branch)

1. **Prerequisites:**
- AWS account (free tier RDS db.t3.micro).
- Python 3.9+, Git.

2. **Setup AWS:**
- Create S3 bucket (upload raw CSV)
- Extract raw file, clean it and upload cleaned CSV
- Create RDS Postgres: db.t3.micro, public access, security group inbound 5432.
- Upload your cleaned CSV in RDS.

3. **Local Run:**
```bash
git clone https://github.com/garvchawla5678/ETL-Pipeline-project.git
cd ETL-Pipeline-project
cp .env.example .env  # Update with RDS creds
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
