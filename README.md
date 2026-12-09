# customer-risk-spend-analytic# Customer Risk & Spend Analytics Platform

An end-to-end data engineering, machine learning, and business intelligence platform built to balance consumer card spend growth against portfolio credit risk across 10,000+ customer accounts.

## Architecture & Workflow
* **Relational Data Warehouse (PostgreSQL):** 3NF normalized schema (`customers` and `spend_analytics`) enforced with `CHECK`, `NOT NULL`, and `FOREIGN KEY (ON DELETE CASCADE)` constraints, rejecting ~30% of duplicate or out-of-range records at ingestion.
* **Unsupervised ML Pipeline (Python & scikit-learn):** Normalizes multi-dimensional financial features (Income, Spend, Credit Score, Debt-to-Income Ratio, Late Payments) via `StandardScaler` and segments accounts into **Low**, **Moderate**, and **High Risk** tiers using K-Means clustering ($k=3$), writing results back via an indexed staging-table `UPDATE JOIN`.
* **Executive BI Dashboard (Power BI & DAX):** 1-to-1 relational model featuring cross-filtered KPI cards ($5.00M Total Spend, ~648.7 Avg Credit Score, 10K Accounts), risk distribution visuals, and customer-level drill-down analytics—cutting manual reporting time by ~40%.

## Repository Structure
* `01_schema_setup.sql` — PostgreSQL 3NF table definitions, integrity constraints, and indexes.
* `02_ml_clustering_pipeline.py` — ETL extraction, `StandardScaler` + K-Means segmentation, and staging-table DB update.
* `03_powerbi_dax_measures.dax` — DAX formulas for portfolio KPIs and risk exposure metrics.
* `Customer_Risk_Analytics_Interview_Deck.pptx` — Executive walkthrough and strategic recommendations deck.

## Quick Setup
1. Run `01_schema_setup.sql` in PostgreSQL to initialize tables and constraints.
2. Configure database credentials in `02_ml_clustering_pipeline.py` and run `python 02_ml_clustering_pipeline.py`.
3. Connect Power BI Desktop to PostgreSQL and load the measures from `03_powerbi_dax_measures.dax`.
