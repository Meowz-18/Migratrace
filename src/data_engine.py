import pandas as pd
import numpy as np
import glob
import os
from dateutil.parser import parse

class DataEngine:
    def __init__(self, data_root):
        self.data_root = data_root
        self.demographic_path = os.path.join(data_root, "api_data_aadhar_demographic")
        self.biometric_path = os.path.join(data_root, "api_data_aadhar_biometric")
        self.enrolment_path = os.path.join(data_root, "api_data_aadhar_enrolment")
        
    def load_dataset(self, folder_path, file_pattern="*.csv"):
        """Loads all CSVs from a directory matching the pattern."""
        all_files = glob.glob(os.path.join(folder_path, file_pattern))
        df_list = []
        for filename in all_files:
            try:
                # Optimized loading: read only necessary cols if dataset is huge
                df = pd.read_csv(filename, parse_dates=['date'], dayfirst=True)
                df_list.append(df)
            except Exception as e:
                print(f"Error loading {filename}: {e}")
        
        if not df_list:
            return pd.DataFrame()
            
        return pd.concat(df_list, ignore_index=True)

    def load_all_data(self):
        print("Loading Demographic Data...")
        self.df_demo = self.load_dataset(self.demographic_path)
        print(f"Loaded {len(self.df_demo)} demographic records.")
        
        print("Loading Enrolment Data...")
        self.df_enrol = self.load_dataset(self.enrolment_path)
        print(f"Loaded {len(self.df_enrol)} enrolment records.")
        
        # print("Loading Biometric Data...")
        # self.df_bio = self.load_dataset(self.biometric_path) # Optional for now

        return self.df_demo, self.df_enrol

    def clean_data(self, df):
        """Standard cleaning pipeline."""
        # Standardize Strings
        if 'district' in df.columns:
            df['district'] = df['district'].str.title().str.strip()
        if 'state' in df.columns:
            df['state'] = df['state'].str.title().str.strip()
            
        # Frequency Imuptation for Missing District/Pin
        if 'district' in df.columns:
            mode_dist = df['district'].mode()[0]
            df['district'] = df['district'].fillna(mode_dist)
            
        # Ensure PIN is numeric string
        if 'pincode' in df.columns:
            df['pincode'] = pd.to_numeric(df['pincode'], errors='coerce').fillna(0).astype(int)
            
        # Normalize District Names
        if 'district' in df.columns:
            df = self.normalize_district_names(df)

        return df

    def normalize_district_names(self, df):
        """Fixes common duplicate district names."""
        name_map = {
            "Gurgaon": "Gurugram",
            "Bangalore": "Bengaluru",
            "Bangalore Urban": "Bengaluru Urban",
            "Calcutta": "Kolkata",
            "Bombay": "Mumbai City",
            "Madras": "Chennai",
            "Allahabad": "Prayagraj",
            "Baroda": "Vadodara",
            # Add more as discovered
            "Delhi": "Delhi", # Standardize if multiple variants exist like New Delhi vs Delhi set context
        }
        
        # Apply mapping
        df['district'] = df['district'].replace(name_map)
        return df

    def engineer_features(self):
        """Creates Migration Intensity and Pressure Score Feature Sets."""
        
        # 1. Aggregate Demographic Updates (Migration Proxy)
        # Assuming demo_age_5_17 and demo_age_17_ covers significant migration age groups
        self.df_demo['total_updates'] = self.df_demo.get('demo_age_5_17', 0) + self.df_demo.get('demo_age_17_', 0)
        
        # Group by District and Month
        # Ensure date is datetime
        self.df_demo['date'] = pd.to_datetime(self.df_demo['date'], format='mixed', dayfirst=True)
        self.df_demo['month'] = self.df_demo['date'].dt.to_period('M')
        
        migration_stats = self.df_demo.groupby(['state', 'district', 'month'])['total_updates'].sum().reset_index()
        migration_stats.rename(columns={'total_updates': 'migration_inflow'}, inplace=True)
        
        # 2. Get Population Proxy (from Enrolments - cumulative sum?)
        # For this hackathon, we might just normalize by the max inflow to get relative intensity 0-1
        # Or estimate pop from enrolment rate (e.g. enrolment * 100 approx) - purely hypothetical
        
        # Let's compute 'Migration_Intensity' as Inflow per District / Avg Inflow across all districts
        avg_inflow = migration_stats['migration_inflow'].mean()
        migration_stats['migration_intensity'] = migration_stats['migration_inflow'] / avg_inflow
        
        # 3. Compute 'Migration Pressure Score' (Composite)
        # Using Rigorous Model from src.models.pressure
        from models.pressure import PressureCalculator
        
        print("Calculating Migration Pressure Score (MPS)...")
        pressure_calc = PressureCalculator()
        migration_stats = pressure_calc.calculate_mps(migration_stats)
        
        # Calculate Rolling Rate of Change for velocity (needed for clustering input)
        migration_stats['inflow_velocity'] = migration_stats.groupby(['state', 'district'])['migration_inflow'].diff().fillna(0)
        max_vel = migration_stats['inflow_velocity'].abs().max() + 1
        migration_stats['norm_velocity'] = migration_stats['inflow_velocity'] / max_vel
        
        # 4. Clustering to identify Hubs
        from models.cluster import ClusterModel
        print("Clustering Districts...")
        cluster_model = ClusterModel()
        migration_stats = cluster_model.train(migration_stats)

        return migration_stats

if __name__ == "__main__":
    # Test Run
    root = r"c:/VS code/Antigravity/UIDAI hackathon/Migratrace"
    engine = DataEngine(root)
    df_demo, df_enrol = engine.load_all_data()
    
    engine.df_demo = engine.clean_data(engine.df_demo)
    engine.df_enrol = engine.clean_data(engine.df_enrol)
    
    features = engine.engineer_features()
    print("Feature Engineering Complete. Sample:")
    print(features.head())
    
    # Save processed
    os.makedirs(os.path.join(root, "data/processed"), exist_ok=True)
    features.to_csv(os.path.join(root, "data/processed/migration_features.csv"), index=False)
