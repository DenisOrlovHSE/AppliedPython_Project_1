import pandas as pd
import plotly.graph_objects as go


def plot_city_data(df, city):
    city_data = df[df['city'] == city].copy()
    city_data['timestamp'] = pd.to_datetime(city_data['timestamp'])
    city_data = city_data.sort_values('timestamp')
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=city_data['timestamp'],
        y=city_data['temperature'],
        mode='lines',
        name='Temperature',
        line=dict(color='darkblue', width=1),
        opacity=0.7
    ))
    
    fig.add_trace(go.Scatter(
        x=city_data['timestamp'],
        y=city_data['moving_avg_30d'],
        mode='lines',
        name='30-day Moving Average',
        line=dict(color='orange', width=2)
    ))
    
    anomalies = city_data[city_data['is_anomaly']]
    fig.add_trace(go.Scatter(
        x=anomalies['timestamp'],
        y=anomalies['temperature'],
        mode='markers',
        name='Anomalies',
        marker=dict(color='red', size=8, symbol='diamond'),
        hovertemplate='<b>Anomaly</b><br>Date: %{x}<br>Temp: %{y:.2f}°C<extra></extra>'
    ))
    for season in city_data['season'].unique():
        season_data = city_data[city_data['season'] == season]
        mean = season_data['season_mean'].iloc[0]
        
        fig.add_hline(
            y=mean,
            line_dash="dash",
            line_color="green",
            opacity=0.3,
            annotation_text=f"{season.capitalize()} Mean",
            annotation_position="right"
        )
    
    max_date = city_data['timestamp'].max()
    min_date = max_date - pd.Timedelta(days=730)
    
    fig.update_layout(
        title=f"Temperature Analysis - {city}",
        xaxis_title="Date",
        yaxis_title="Temperature (°C)",
        hovermode='x unified',
        height=500,
        template="plotly_white",
        xaxis=dict(
            range=[min_date, max_date]
        )
    )
    return fig


def plot_temperature_distribution(season_hist, current_temp, season_mean, season_std, city, season):
    lower_bound = season_mean - 2 * season_std
    upper_bound = season_mean + 2 * season_std
    is_anomalous = current_temp < lower_bound or current_temp > upper_bound
    
    fig = go.Figure()

    fig.add_trace(go.Histogram(
        x=season_hist['temperature'],
        nbinsx=30,
        name='Historical Temps',
        marker_color='lightblue',
        opacity=0.7
    ))
    fig.add_vline(
        x=season_mean,
        line_dash="dash",
        line_color="green",
        line_width=2,
        name="Mean",
        annotation_text="Mean",
        annotation_position="top"
    )
    fig.add_vline(
        x=current_temp,
        line_dash="solid",
        line_color="red" if is_anomalous else "darkblue",
        line_width=3,
        name="Current Temp",
        annotation_text=f"Current: {current_temp:.1f}°C",
        annotation_position="top"
    )
    fig.add_vrect(
        x0=lower_bound,
        x1=upper_bound,
        fillcolor="lightgreen",
        opacity=0.1,
        layer="below",
        line_width=0,
        name="Normal Range (±2σ)"
    )
    
    fig.update_layout(
        title=f"{season.capitalize()} Temperature Distribution - {city}",
        xaxis_title="Temperature (°C)",
        yaxis_title="Frequency",
        height=400,
        showlegend=True,
        template="plotly_white",
        hovermode='x unified'
    )
    
    return fig