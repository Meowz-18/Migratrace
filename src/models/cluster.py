import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
import joblib

class ClusterModel:
    def __init__(self, n_clusters=4):
        self.n_clusters = n_clusters
        self.kmeans = KMeans(n_clusters=n_clusters, random_state=42)
        self.scaler = StandardScaler()
        
    def train(self, df):
        """
        Expects a DataFrame with 'migration_intensity' and 'inflow_velocity'.
        Returns the dataframe with a 'cluster_id' and 'cluster_label' column.
        """
        features = df[['migration_intensity', 'norm_velocity']].fillna(0)
        
        # Scale features
        scaled_features = self.scaler.fit_transform(features)
        
        # Fit KMeans
        self.kmeans.fit(scaled_features)
        
        df['cluster_id'] = self.kmeans.labels_
        
        # Map clusters to labels (Heuristic based on centers)
        # We need to analyze cluster centers to name them
        centers = self.kmeans.cluster_centers_
        # Inverse transform to interpret
        centers_orig = self.scaler.inverse_transform(centers)
        
        # Logic to label clusters: 
        # High Intensity, High Velocity -> "Emerging Urban Hub"
        # High Intensity, Low Velocity -> "Saturated Metro"
        # Low Intensity, Low Velocity -> "Stable"
        # High Outflow (if negative velocity/intensity)? -> "Outflow/Rural"
        
        # Simplified labeling map (requires manual inspection usually, but auto-labeling here):
        # Sort centers by Intensity
        sorted_indices = centers_orig[:, 0].argsort() # Sort by intensity
        
        label_map = {}
        # Assign rank 0..3
        for rank, cluster_idx in enumerate(sorted_indices):
            # Checking velocity for nuance
            velocity = centers_orig[cluster_idx, 1]
            intensity = centers_orig[cluster_idx, 0]
            
            if intensity > 1.5: # Arbitrary high z-score equivalent logic? No, this is original scale
                # High Intensity
                if velocity > 0.5:
                    label_map[cluster_idx] = "Emerging Urban Hub"
                else:
                    label_map[cluster_idx] = "Saturated Metro"
            elif intensity < 0.5:
                 label_map[cluster_idx] = "Stable/Rural"
            else:
                 label_map[cluster_idx] = "Transition Zone"
                 
        # Fallback simple labeling if dynamic fails logic
        labels = ["Stable/Rural", "Transition Zone", "Saturated Metro", "Emerging Urban Hub"]
        # Just map normalized score to these 4 bins for simplicity in hackathon
        
        df['cluster_label'] = df['cluster_id'].apply(lambda x: f"Cluster {x}") # Placeholder
        
        return df

    def save(self, path):
        joblib.dump(self.kmeans, path)
