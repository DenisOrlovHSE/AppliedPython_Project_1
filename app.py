import streamlit as st
import pandas as pd
from pathlib import Path

from data_processing.processors import SynchronousProcessor
from api.owm import OWMClient

from utils.plotting import (
    plot_city_data,
    plot_temperature_distribution
)


DEFAULT_DATA_PATH = "datasets/temperature_data.csv"


@st.cache_data
def load_temperature_data(uploaded_file = None, use_default: bool = True) -> pd.DataFrame | None:
    try:
        if uploaded_file is not None:
            df = pd.read_csv(uploaded_file)
        elif use_default:
            if Path(DEFAULT_DATA_PATH).exists():
                df = pd.read_csv(DEFAULT_DATA_PATH)
            else:
                st.error(f"Default dataset not found at {DEFAULT_DATA_PATH}")
                return None
        else:
            return None
        return df
    except Exception as e:
        st.error(f"Error loading data: {str(e)}")
        return None
    

def validate_dataframe(df: pd.DataFrame) -> bool:
    required_columns = {'city', 'timestamp', 'temperature', 'season'}
    if not required_columns.issubset(df.columns):
        missing = required_columns - set(df.columns)
        st.error(f"Missing required columns: {', '.join(missing)}")
        return False
    return True


@st.cache_data
def process_temperature_data(df) -> pd.DataFrame | None:
    if not validate_dataframe(df):
        return None
    processor = SynchronousProcessor()
    return processor.process(df)


def analyze_with_api(city, api_key) -> float | None:
    try:
        client = OWMClient()
        weather = client.get_weather(city, api_key, units='metric')
        if weather is None:
            st.error("Failed to retrieve weather data. Please check your API key.")
            return None
        current_temp = weather.main.temp
        return current_temp
    except Exception as e:
        st.error(f"Error fetching weather: {str(e)}")
        return None


def get_season_for_date(date) -> str:
    month = pd.to_datetime(date).month
    if month in [12, 1, 2]:
        return "winter"
    elif month in [3, 4, 5]:
        return "spring"
    elif month in [6, 7, 8]:
        return "summer"
    else:
        return "autumn"

@st.cache_data
def get_anomaly_summary(processed_df) -> pd.DataFrame:
    """Calculate anomaly statistics by city"""
    anomaly_summary = processed_df.groupby('city')['is_anomaly'].agg(['sum', 'count'])
    anomaly_summary['percentage'] = (anomaly_summary['sum'] / anomaly_summary['count'] * 100).round(2)
    anomaly_summary.columns = ['Anomalies', 'Total Records', 'Percentage (%)']
    anomaly_summary = anomaly_summary.sort_values('Anomalies', ascending=False)
    return anomaly_summary

@st.cache_data
def get_season_stats(processed_df) -> pd.DataFrame:
    """Calculate temperature statistics by season"""
    season_stats = processed_df.groupby(['city', 'season']).agg({
        'temperature': ['mean', 'std', 'min', 'max', 'count']
    }).round(2)
    season_stats.columns = ['Mean', 'Std Dev', 'Min', 'Max', 'Count']
    return season_stats


st.set_page_config(
    page_title="Temperature Data Analysis",
    page_icon="🌡️",
    layout="wide"
)

st.title("🌡️ Temperature Data Analysis & Anomaly Detection")
st.markdown("Upload your temperature dataset and analyze patterns, detect anomalies, and compare with live weather data")

with st.sidebar:
    st.header("⚙️ Configuration")

    uploaded_file = st.file_uploader(
        "Upload temperature data (CSV)",
        type=["csv"],
        help="CSV with columns: city, timestamp, temperature, season"
    )

    use_default = st.checkbox(
        "Use default dataset",
        value=True,
        help="Uses temperature_data.csv if no file uploaded"
    )

    api_key = st.text_input(
        "OpenWeatherMap API Key",
        type="password",
        help="Enter your OpenWeatherMap API key to fetch live weather data"
    )

df = load_temperature_data(uploaded_file, use_default=use_default)
processed_df = None

if df is not None:
    try:
        processed_df = process_temperature_data(df)
        if processed_df is None:
            st.error("Data processing failed due to validation errors. Please check the dataset format.")
        else:
            st.success(f"✓ Loaded {len(df):,} records from {df['city'].nunique()} cities")
    except Exception as e:
        st.error(f"Failed to load and process data: {str(e)}")
else:
    st.info("Please upload a temperature dataset or enable 'Use default dataset' to get started")

if processed_df is not None:

    tab1, tab2, tab3 = st.tabs(["📊 Data Overview", "📈 City Analysis", "🌍 Live Weather"])
    
    with tab1:
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Records", f"{len(df):,}")
        with col2:
            st.metric("Cities", df['city'].nunique())
        with col3:
            anomaly_count = processed_df['is_anomaly'].sum()
            st.metric("Anomalies Found", f"{anomaly_count:,}")
        
        st.divider()
        
        st.subheader("Anomaly Summary by City")
        anomaly_summary = get_anomaly_summary(processed_df)
        st.dataframe(anomaly_summary, width='stretch')
        
        st.divider()
        
        st.subheader("Temperature Statistics by Season")
        season_stats = get_season_stats(processed_df)
        st.dataframe(season_stats, width='stretch')
    
    with tab2:
        selected_city = st.selectbox(
            "Select a city to analyze",
            options=sorted(processed_df['city'].unique()),
            key="city_selector"
        )
        
        if selected_city:
            fig = plot_city_data(processed_df, selected_city)
            st.plotly_chart(fig, width='stretch')
            
            st.divider()
            
            city_data = processed_df[processed_df['city'] == selected_city]
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Average Temperature", f"{city_data['temperature'].mean():.2f}°C")
            with col2:
                st.metric("Std Deviation", f"{city_data['temperature'].std():.2f}°C")
            with col3:
                anomaly_pct = (city_data['is_anomaly'].sum() / len(city_data) * 100)
                st.metric("Anomalies %", f"{anomaly_pct:.2f}%")
            
            st.divider()
            
            st.subheader(f"Seasonal Statistics - {selected_city}")
            season_breakdown = city_data.groupby('season').agg({
                'temperature': ['mean', 'std', 'min', 'max'],
                'is_anomaly': 'sum'
            }).round(2)
            season_breakdown.columns = ['Mean', 'Std Dev', 'Min', 'Max', 'Anomalies']
            st.dataframe(season_breakdown, width='stretch')
            
            st.subheader(f"Recent Data - {selected_city}")
            recent = city_data.tail(30)[['timestamp', 'temperature', 'season', 'moving_avg_30d', 'is_anomaly']].copy()
            recent['is_anomaly'] = recent['is_anomaly'].map({True: '⚠️ Yes', False: 'No'})
            st.dataframe(recent[::-1], width='stretch')
    

    with tab3:
        st.subheader("🌍 Analyze Live Weather Data")
        
        city_for_weather = st.selectbox(
            "Select city for live weather analysis",
            options=sorted(processed_df['city'].unique()),
            key="weather_selector"
        )
        
        
        fetch_button = st.button("🔄 Fetch Current Temperature", width='stretch')

        if fetch_button:
            if not api_key:
                st.error("Please provide OpenWeatherMap API key")
            else:
                with st.spinner("Fetching current weather..."):
                    current_temp = analyze_with_api(city_for_weather, api_key)
                
                if current_temp is not None:
                    st.success(f"✓ Current temperature in {city_for_weather}: **{current_temp:.2f}°C**")
                    
                    city_hist = processed_df[processed_df['city'] == city_for_weather]
                    current_season = get_season_for_date(pd.Timestamp.now())
                    season_data = city_hist[city_hist['season'] == current_season]
                    
                    if len(season_data) > 0:
                        season_mean = season_data['season_mean'].iloc[0]
                        season_std = season_data['season_std'].iloc[0]
                        
                        st.divider()
                        st.subheader(f"Analysis for {current_season.capitalize()}")
                        
                        col1, col2, col3, col4 = st.columns(4)
                        with col1:
                            st.metric("Current Temp", f"{current_temp:.2f}°C")
                        with col2:
                            st.metric("Season Mean", f"{season_mean:.2f}°C")
                        with col3:
                            st.metric("Season Std Dev", f"{season_std:.2f}°C")
                        with col4:
                            diff = current_temp - season_mean
                            st.metric("Difference from Mean", f"{diff:+.2f}°C")
                        
                        st.divider()
                        
                        lower_bound = season_mean - 2 * season_std
                        upper_bound = season_mean + 2 * season_std
                        
                        is_anomalous = current_temp < lower_bound or current_temp > upper_bound
                        
                        if is_anomalous:
                            st.warning(f"⚠️ **ANOMALY DETECTED!**")
                            if current_temp < lower_bound:
                                st.write(f"Current temperature is **{abs(current_temp - lower_bound):.2f}°C below** the lower bound ({lower_bound:.2f}°C)")
                            else:
                                st.write(f"Current temperature is **{current_temp - upper_bound:.2f}°C above** the upper bound ({upper_bound:.2f}°C)")
                        else:
                            st.success("✓ Temperature is within normal range for this season")
                        
                        season_hist = city_hist[city_hist['season'] == current_season]
                        fig = plot_temperature_distribution(
                            season_hist=season_hist,
                            current_temp=current_temp,
                            season_mean=season_mean,
                            season_std=season_std,
                            city=city_for_weather,
                            season=current_season
                        )
                        st.plotly_chart(fig, width='stretch')
                    else:
                        st.warning(f"No historical data available for {current_season} season in {city_for_weather}")

