import pandas as pd
import numpy as np
from sqlalchemy import create_engine, text
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans

# ---------------------------------------------------------
# Database Configuration
# ---------------------------------------------------------
DB_USER = "postgres"
DB_PASS = "your_password_here"
DB_HOST = "localhost"
DB_PORT = "5432"
DB_NAME = "customer_analytics"

DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
engine = create_engine(DATABASE_URL)

def run_pipeline():
    print("[1/4] Extracting data from PostgreSQL...")
    query = """
        SELECT 
            c.customer_id,
            c.annual_income,
            s.credit_score,
            s.monthly_spend,
            s.debt_to_income_ratio,
            s.late_payments
        FROM customers c
        JOIN spend_analytics s ON c.customer_id = s.customer_id;
    """
    df = pd.read_sql(query, engine)
    print(f"Retrieved {len(df)} records for clustering.")

    # ---------------------------------------------------------
    # Feature Engineering & Normalization
    # ---------------------------------------------------------
    print("[2/4] Normalizing multi-dimensional features using StandardScaler...")
    features = ['annual_income', 'credit_score', 'monthly_spend', 'debt_to_income_ratio', 'late_payments']
    X = df[features]

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    # ---------------------------------------------------------
    # K-Means Unsupervised Clustering
    # ---------------------------------------------------------
    print("[3/4] Fitting K-Means Clustering (k=3)...")
    kmeans = KMeans(n_clusters=3, random_state=42, n_init=10)
    df['risk_cluster'] = kmeans.fit_predict(X_scaled)

    # Map cluster numbers to meaningful risk labels based on average credit score & DTI
    cluster_summary = df.groupby('risk_cluster')[['credit_score', 'debt_to_income_ratio', 'late_payments']].mean()
    print("Cluster Profiling Summary:\n", cluster_summary)

    # Risk ranking logic (higher DTI & lower credit score -> High Risk)
    risk_rank = cluster_summary.sort_values(by='credit_score', ascending=True).index.tolist()
    label_map = {
        risk_rank[0]: 'High Risk',
        risk_rank[1]: 'Moderate Risk',
        risk_rank[2]: 'Low Risk'
    }
    df['risk_label'] = df['risk_cluster'].map(label_map)

    # ---------------------------------------------------------
    # Database In-Place Update via Staging Table
    # ---------------------------------------------------------
    print("[4/4] Writing cluster labels back to PostgreSQL warehouse...")
    staging_df = df[['customer_id', 'risk_cluster', 'risk_label']]
    
    with engine.begin() as conn:
        staging_df.to_sql('temp_risk_staging', conn, if_exists='replace', index=False)
        
        update_sql = """
            UPDATE spend_analytics sa
            SET 
                risk_cluster = trs.risk_cluster,
                risk_label = trs.risk_label
            FROM temp_risk_staging trs
            WHERE sa.customer_id = trs.customer_id;
            
            DROP TABLE IF EXISTS temp_risk_staging;
        """
        conn.execute(text(update_sql))
        
    print("Pipeline executed successfully! Power BI dashboard is ready for refresh.")

if __name__ == "__main__":
    run_pipeline()
