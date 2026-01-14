import pandas as pd
import os

def analyze_data():
    path = "data/processed/migration_features.csv"
    if not os.path.exists(path):
        print("Data file not found.")
        return

    df = pd.read_csv(path)
    
    print("Unique States:")
    states = sorted(df['state'].unique())
    for s in states:
        print(f"'{s}'")
        
    print("\nTotal Unique Districts:", len(df['district'].unique()))
    
    # Check for potential duplicates (case insensitive or similar names)
    print("\nPotential Duplicate Districts (Case Insensitive Check):")
    districts = df['district'].unique()
    dist_lower = {}
    for d in districts:
        lower = d.lower().strip()
        if lower in dist_lower:
            print(f"Duplicate found: '{d}' and '{dist_lower[lower]}'")
        else:
            dist_lower[lower] = d

if __name__ == "__main__":
    analyze_data()
