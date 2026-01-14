import streamlit as st
import pandas as pd
import plotly.express as px
import os
import sys

# Add src to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from src.insights_gen import InsightGenerator

st.set_page_config(page_title="Migra-Trace 2026", layout="wide")

st.title("Migra-Trace 2026: Real-time Urban Mobility Engine")
st.markdown("""
<style>
    /* Global app background */
    .stApp {
        background-color: #f8f9fa;
    }
    
    /* Metrics styling (Cards) */
    div[data-testid="stMetric"] {
        background-color: #ffffff;
        border-radius: 12px;
        padding: 15px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.05);
        border: 1px solid #e0e0e0;
    }
    
    /* Tab Styling */
    button[data-baseweb="tab"] {
        border-radius: 8px;
        margin: 0 4px;
        font-weight: 600;
    }
    
    /* Sidebar Styling */
    section[data-testid="stSidebar"] {
        background-color: #ffffff;
        border-right: 1px solid #e0e0e0;
    }
    
    /* Headers */
    h1, h2, h3 {
        font-family: 'Inter', sans-serif;
        color: #1f2937;
    }
</style>
""", unsafe_allow_html=True)

st.markdown("### UIDAI Hackathon Submission | Track: Urban Planning")

# Load Data
@st.cache_data
def load_data():
    path = "data/processed/migration_features.csv"
    if not os.path.exists(path):
        return pd.DataFrame()
    return pd.read_csv(path)

df = load_data()

if df.empty:
    st.warning("Data pipeline has not run yet. Please run `src/data_engine.py`.")
else:
    # Sidebar
    st.sidebar.header("Filters")
    
    # State Allowlist
    ALLOWED_STATES = [
        "Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chhattisgarh", "Goa", "Gujarat", 
        "Haryana", "Himachal Pradesh", "Jharkhand", "Jammu & Kashmir", "Karnataka", "Kerala", 
        "Madhya Pradesh", "Maharashtra", "Manipur", "Meghalaya", "Mizoram", "Nagaland", "Odisha", 
        "Punjab", "Rajasthan", "Sikkim", "Tamil Nadu", "Telangana", "Tripura", "Uttar Pradesh", 
        "Uttarakhand", "West Bengal", "Delhi"
    ]
    
    # Filter Data for Allowed States
    df = df[df['state'].isin(ALLOWED_STATES)]
    
    if df.empty:
         st.error("No data found for the allowed states.")
    else:
        selected_state = st.sidebar.selectbox("Select State", sorted(df['state'].unique()))
        
        df_state = df[df['state'] == selected_state]
        
        # Tabs
        tab1, tab2, tab3 = st.tabs(["🚀 Executive Insights", "🗺️ Migration Map", "📈 Forecasts"])
        
        with tab1:
            st.header(f"Executive Brief for {selected_state}")
            generator = InsightGenerator()
            
            # Summary
            summary = generator.generate_executive_summary(df_state)
            st.markdown(summary)
            
            # Top 5 Table
            st.subheader("Top High-Pressure Districts (Actionable Triage)")
            
            # Generate clean status columns for the table
            def get_status_action(row):
                score = row['migration_pressure_score']
                if score > 80: return "🔴 Critical", "Increase PDS Grain Allocation by 15%"
                elif score > 60: return "🟡 Warning", "Schedule 3 Mobile Biometric Camps"
                elif score > 40: return "🟢 Stable", "Monitor emerging 18-25 trends"
                else: return "ℹ️ Normal", "Routine Monitoring"
    
            top_5 = df_state.sort_values(by='migration_pressure_score', ascending=False).head(5).copy()
            top_5[['Status', 'Recommended Action']] = top_5.apply(
                lambda x: pd.Series(get_status_action(x)), axis=1
            )
            
            st.table(top_5[['district', 'migration_pressure_score', 'Status', 'Recommended Action']])
            
        with tab2:
            st.header("Migration Velocity Map")
            
            # Load Centroids
            from src.district_mapper import get_indian_centroids
            centroids = get_indian_centroids()
            
            # Map Centroids to Data
            def get_lat_lon(district):
                return centroids.get(district, {"lat": 0, "lon": 0})
                
            df_state['lat'] = df_state['district'].apply(lambda x: get_lat_lon(x)['lat'])
            df_state['lon'] = df_state['district'].apply(lambda x: get_lat_lon(x)['lon'])
            
            # Filter out districts with missing centroids
            df_map = df_state[(df_state['lat'] != 0) & (df_state['lon'] != 0)].copy()
            
            # Load State GeoJSON
            @st.cache_data
            def load_state_geojson():
                url = "https://gist.githubusercontent.com/jbrobst/56c13bbbf9d97d187fea01ca62ea5112/raw/india_states.geojson"
                import requests
                try:
                    response = requests.get(url)
                    return response.json()
                except:
                    return None

            geojson_data = load_state_geojson()
            state_feature = None
            if geojson_data:
                for feature in geojson_data['features']:
                    if feature['properties']['ST_NM'] == selected_state:
                        state_feature = feature
                        break

            if df_map.empty:
                st.warning("No coordinate data available for map.")
            else:
                import plotly.graph_objects as go
                
                # Base Scatter Mapbox
                fig = px.scatter_mapbox(
                    df_map,
                    lat="lat",
                    lon="lon",
                    size="migration_intensity",
                    color="migration_pressure_score",
                    color_continuous_scale="RdYlBu_r", # Reverse for Red=High
                    size_max=50, # Increased for better visibility
                    zoom=6,
                    hover_name="district",
                    hover_data=["migration_inflow", "norm_velocity", "cluster_label"],
                    # title=f"Migration Pressure: {selected_state} (Live)", # Moved to st.subheader for better layout control
                    mapbox_style="carto-positron", # Brighter style
                    height=600, # Optimized height to fit screen
                    opacity=0.7 # Better handling of overlaps
                )
                
                # Add State Border if available
                if state_feature:
                    # Extract coordinates for the border
                    # GeoJSON polygons can be nested. Flattening simply for single polygon or multi-polygon
                    # This is a simplified handler. 
                    
                    # Add highlight layer using Mapbox layers
                    fig.update_layout(
                        mapbox={
                            "layers": [
                                {
                                    "source": state_feature,
                                    "type": "line",
                                    "color": "black",
                                    "below": "traces", # Draw below bubbles
                                    "opacity": 0.8,
                                    "line": {"width": 2}
                                }
                            ]
                        }
                    )

                fig.update_layout(margin={"r":0,"t":0,"l":0,"b":0})
                st.subheader(f"Migration Pressure: {selected_state} (Live)")
                st.plotly_chart(fig, use_container_width=True)
        
    with tab3:
        st.header("Predictive Forecasts (Q3/Q4 2026)")
        dist = st.selectbox("Select District for Deep-Dive", df_state['district'].unique())
        
        # Load and Train Forecast Model
        from src.models.forecast import ForecastModel
        import plotly.graph_objects as go
        import numpy as np
        
        # Filter data for district
        df_dist = df[df['district'] == dist].copy()
        # Fix: CSV has 'month' column (e.g., '2023-01'), not 'date'
        df_dist['date'] = pd.to_datetime(df_dist['month'].astype(str))
        df_dist = df_dist.sort_values('date')
        
        if len(df_dist) < 4:
            st.warning("Insufficient data for forecasting. Need at least 4 months of history.")
        else:
            model = ForecastModel()
            model.train(df_dist)
            
            # Predict next 6 months
            future_preds = model.predict_next_6_months(df_dist)
            
            # Confidence Intervals (Heuristic based on volatility)
            volatility = df_dist['migration_inflow'].std()
            lower_bound = [max(0, p - 1.96 * volatility) for p in future_preds] # 95% CI roughly
            upper_bound = [p + 1.96 * volatility for p in future_preds]
            
            # Create Dates
            last_date = df_dist['date'].iloc[-1]
            future_dates = [last_date + pd.DateOffset(months=i+1) for i in range(6)]
            
            # Calculate Growth
            last_actual = df_dist['migration_inflow'].iloc[-1]
            final_pred = future_preds[-1]
            growth_pct = ((final_pred - last_actual) / last_actual) * 100
            
            st.metric(label=f"Projected Growth by {future_dates[-1].strftime('%b %Y')}", 
                      value=f"{final_pred:.0f} Inflow", 
                      delta=f"{growth_pct:.1f}%")
            
            # Plot
            fig = go.Figure()
            
            # Historical
            fig.add_trace(go.Scatter(x=df_dist['date'], y=df_dist['migration_inflow'], mode='lines+markers', name='Historical'))
            
            # Forecast
            fig.add_trace(go.Scatter(x=future_dates, y=future_preds, mode='lines+markers', name='Forecast', line=dict(dash='dash')))
            
            # Confidence Interval (Shaded)
            fig.add_trace(go.Scatter(
                x=future_dates + future_dates[::-1],
                y=upper_bound + lower_bound[::-1],
                fill='toself',
                fillcolor='rgba(0,100,80,0.2)',
                line=dict(color='rgba(255,255,255,0)'),
                hoverinfo="skip",
                showlegend=True,
                name='95% Confidence Interval'
            ))
            
            fig.update_layout(title=f"Migration Inflow Forecast: {dist}", xaxis_title="Date", yaxis_title="Inflow Volume")
            st.plotly_chart(fig, use_container_width=True)
