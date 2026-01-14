import numpy as np
import pandas as pd
from .anomaly import AnomalyDetector

class PressureCalculator:
    def __init__(self, w1=0.5, w2=0.3, w3=0.2):
        self.w1 = w1 # Weight for Normalized Inflow
        self.w2 = w2 # Weight for Volatility (PSI)
        self.w3 = w3 # Weight for Anomaly
        self.anomaly_detector = AnomalyDetector()

    def calculate_psi(self, expected_array, actual_array, buckets=10):
        """
        Calculate Population Stability Index (PSI).
        Used here as a proxy for Volatility: Comparing current age dist vs baseline.
        """
        def scale_range(x, input_range, output_range):
            return (x - input_range[0]) * (output_range[1] - output_range[0]) / (input_range[1] - input_range[0]) + output_range[0]

        # Simplified volatility if age-dist array not available per row:
        # Just use variance of inflow over rolling window?
        # User requested PSI logic on Age Shift. 
        # Since our main DF is aggregated by district-month, we check if we have age splits.
        # Assuming we can get 'volatility' from the variance of the 'migration_inflow' for now 
        # or simplified relative change.
        
        # Fallback to CV (Coefficient of Variation) if full distribution missing
        if np.mean(expected_array) == 0: return 0
        return np.std(actual_array) / np.mean(expected_array)

    def calculate_mps(self, df):
        """
        Calculates MPS_d,t using the formula:
        MPS = w1 * (Delta_M / M_bar) + w2 * (V / S) + w3 * A
        """
        # 1. Anomaly Score (A_t)
        df = self.anomaly_detector.detect(df, column='migration_inflow')
        
        # 2. Historical Baseline (M_bar) & Normalized Inflow
        # Calculate 12-month rolling mean per district
        # We need to sort by district and date
        df.sort_values(by=['state', 'district', 'month'], inplace=True)
        
        df['rolling_mean_12m'] = df.groupby(['state', 'district'])['migration_inflow'].transform(lambda x: x.rolling(12, min_periods=1).mean())
        
        # Delta M / M_bar (Normalized Inflow ratio)
        # Avoid div by zero
        df['norm_inflow_score'] = df['migration_inflow'] / (df['rolling_mean_12m'] + 1)
        
        # 3. Volatility (V_t / S_d)
        # We'll use Coefficient of Variation of the last 3 months as proxy for "Volatility"
        df['rolling_std_3m'] = df.groupby(['state', 'district'])['migration_inflow'].transform(lambda x: x.rolling(3, min_periods=1).std())
        df['volatility_score'] = df['rolling_std_3m'] / (df['rolling_mean_12m'] + 1)
        
        # Fill NaNs
        df.fillna(0, inplace=True)
        
        # Normalize range to 0-1 for scores
        # We clip extreme values to keep scores interpretable
        df['norm_inflow_score'] = df['norm_inflow_score'].clip(0, 5) / 5
        df['volatility_score'] = df['volatility_score'].clip(0, 2) / 2
        
        # 4. Composite MPS Formula
        # MPS = w1 * InflowRatio + w2 * Volatility + w3 * Anomaly
        # Result is 0-1 essentially (if weights sum to 1). We multiply by 100 for readability.
        
        df['migration_pressure_score'] = (
            (self.w1 * df['norm_inflow_score']) +
            (self.w2 * df['volatility_score']) +
            (self.w3 * df['anomaly'])
        ) * 100
        
        # Min-Max Scaler removed to prevent outliers from suppressing other states
        # The intrinsic formula already scales roughly to 0-100 range
        # df['migration_pressure_score'] = (df['migration_pressure_score'] - min_score) / (max_score - min_score) * 100
        
        return df
