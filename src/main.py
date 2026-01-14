import os
import pandas as pd
from data_engine import DataEngine
from models.cluster import ClusterModel
from models.forecast import ForecastModel

def main():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    print(f"Project Root: {root}")
    
    # 1. Data Pipeline
    engine = DataEngine(root)
    df_demo, df_enrol = engine.load_all_data()
    
    if df_demo.empty:
        print("CRITICAL: No demographic data found.")
        return

    engine.df_demo = engine.clean_data(engine.df_demo)
    features = engine.engineer_features()
    
    print(f"Features Generated: {features.shape}")
    
    # 2. Clustering
    print("Training Cluster Model...")
    cluster_model = ClusterModel(n_clusters=4)
    features = cluster_model.train(features)
    print("Clustering Complete.")
    print(features['cluster_label'].value_counts())
    
    # 3. Forecasting (Optional Training)
    # print("Training Forecast Model...")
    # forecaster = ForecastModel()
    # forecaster.train(features)
    
    # 4. Save
    out_path = os.path.join(root, "data/processed/migration_features.csv")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    features.to_csv(out_path, index=False)
    print(f"Pipeline Complete. Data saved to {out_path}")

if __name__ == "__main__":
    main()
