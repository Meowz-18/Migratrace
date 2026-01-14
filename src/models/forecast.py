import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
import joblib

class ForecastModel:
    def __init__(self):
        self.model = RandomForestRegressor(n_estimators=100, random_state=42)
        
    def prepare_data(self, df, target_col='migration_inflow'):
        """
        Prepares time-series data for supervised learning (lag features).
        """
        # Feature Engineering for Forecasting
        # Lag 1, Lag 2, Lag 3
        df_sorted = df.sort_values(by=['month'])
        
        for lag in [1, 2, 3]:
            df_sorted[f'lag_{lag}'] = df_sorted.groupby(['state', 'district'])[target_col].shift(lag)
            
        df_sorted.dropna(inplace=True)
        return df_sorted

    def train(self, df):
        """
        Trains the model to predict 'migration_inflow' based on lags.
        """
        data = self.prepare_data(df)
        
        features = ['lag_1', 'lag_2', 'lag_3', 'norm_velocity'] # Add more if available
        X = data[features]
        y = data['migration_inflow']
        
        # Handle small datasets gracefully
        if len(X) < 5:
            self.model.fit(X, y)
            print("Warning: Insufficient data for validation split. Trained on full set.")
            return self.model
            
        try:
            X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, shuffle=False)
            self.model.fit(X_train, y_train)
            score = self.model.score(X_test, y_test)
            print(f"Forecast Model R2 Score: {score:.2f}")
        except ValueError:
            # Fallback for any other split errors
            self.model.fit(X, y)
            print("Warning: Split failed. Trained on full set.")
            
        return self.model

    def predict_next_6_months(self, df_district):
        """
        Recursive prediction for next 6 months for a single district.
        """
        # Logic to predict forward iteratively...
        # Simplified placeholder for Hackathon:
        # Just predict next step based on last knowns
        last_row = df_district.iloc[-1]
        
        future_preds = []
        current_lags = [last_row['migration_inflow'], last_row.get('lag_1', 0), last_row.get('lag_2', 0)] # approx
        
        for i in range(6):
            # Input: Lag1, Lag2, Lag3, Velocity (Assumed constant or decaying)
            input_features = np.array([[current_lags[0], current_lags[1], current_lags[2], last_row['norm_velocity']]])
            pred = self.model.predict(input_features)[0]
            future_preds.append(pred)
            
            # Update lags
            current_lags = [pred] + current_lags[:-1]
            
        return future_preds
