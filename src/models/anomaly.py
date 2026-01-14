from sklearn.ensemble import IsolationForest
import pandas as pd
import numpy as np

class AnomalyDetector:
    def __init__(self, contamination=0.05):
        self.model = IsolationForest(contamination=contamination, random_state=42)
        
    def detect(self, df, column='migration_inflow'):
        """
        Returns the dataframe with an 'anomaly_score' column (0 or 1).
        1 = Anomaly, 0 = Normal.
        Note: Sklearn returns -1 for anomaly, 1 for normal. We map -1 -> 1, 1 -> 0.
        """
        # Reshape for sklearn
        X = df[[column]].fillna(0)
        
        preds = self.model.fit_predict(X)
        
        # Convert to binary: anomaly (1) vs normal (0)
        df['anomaly'] = [1 if x == -1 else 0 for x in preds]
        
        return df
