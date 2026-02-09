import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
from datetime import datetime

def create_risk_chart(asteroids):
    """Create risk distribution pie chart"""
    if not asteroids:
        return None
    # Count asteroids by risk level
    risk_counts = {'LOW': 0, 'MEDIUM': 0, 'HIGH': 0, 'CRITICAL': 0}
    for asteroid in asteroids:
        risk_level = asteroid.get('risk_level', 'LOW')
        if risk_level in risk_counts:
            risk_counts[risk_level] += 1
    # Create pie chart
    labels = list(risk_counts.keys())
    values = list(risk_counts.values())
    colors = ['#10B981', '#F59E0B', '#EF4444', '#7C3AED']
    fig = go.Figure(data=[go.Pie(
        labels=labels,
        values=values,
        hole=.3,
        marker=dict(colors=colors)
    )])
    fig.update_layout(
        title="Asteroid Risk Distribution",
        showlegend=True,
        height=400
    )
    return fig.to_json()

def create_timeline_chart(asteroids):
    """Create timeline of asteroid approaches"""
    if not asteroids:
        return None
    # Prepare data
    dates = []
    sizes = []
    risks = []
    names = []
    for asteroid in asteroids:
        try:
            date_str = asteroid.get('close_approach_date', '')
            if date_str:
                dates.append(date_str)
                sizes.append(asteroid.get('diameter_avg_m', 0))
                risks.append(asteroid.get('risk_score', 0))
                names.append(asteroid.get('name', 'Unknown'))
        except:
            continue
    # Create scatter plot
    df = pd.DataFrame({
        'Date': pd.to_datetime(dates),
        'Size': sizes,
        'Risk': risks,
        'Name': names
    })
    fig = px.scatter(
        df,
        x='Date',
        y='Risk',
        size='Size',
        color='Risk',
        hover_name='Name',
        size_max=50,
        color_continuous_scale='RdYlGn_r',
        title="Asteroid Approach Timeline"
    )
    fig.update_layout(
        height=500,
        xaxis_title="Close Approach Date",
        yaxis_title="Risk Score",
        hovermode='closest'
    )
    return fig.to_json()

def create_speed_distance_chart(asteroids):
    """Create speed vs distance scatter plot"""
    if not asteroids:
        return None
    speeds = []
    distances = []
    sizes = []
    risks = []
    names = []
    for asteroid in asteroids:
        speeds.append(asteroid.get('relative_velocity_kms', 0))
        distances.append(asteroid.get('miss_distance_km', 0))
        sizes.append(min(asteroid.get('diameter_avg_m', 0) / 10, 50))  # Scale for visualization
        risks.append(asteroid.get('risk_level', 'LOW'))
        names.append(asteroid.get('name', 'Unknown'))
    # Create color mapping
    risk_colors = {'LOW': '#10B981', 'MEDIUM': '#F59E0B', 'HIGH': '#EF4444', 'CRITICAL': '#7C3AED'}
    colors = [risk_colors.get(r, '#6B7280') for r in risks]
    fig = go.Figure(data=go.Scatter(
        x=distances,
        y=speeds,
        mode='markers',
        marker=dict(
            size=sizes,
            color=colors,
            opacity=0.7,
            line=dict(width=1, color='DarkSlateGrey')
        ),
        text=names,
        hoverinfo='text+x+y'
    ))
    fig.update_layout(
        title="Speed vs Distance Analysis",
        xaxis_title="Miss Distance (km)",
        yaxis_title="Speed (km/s)",
        height=500,
        hovermode='closest'
    )
    # Add danger zone
    fig.add_shape(
        type="rect",
        x0=0, x1=7500000,  # Critical distance
        y0=20, y1=100,     # Critical speed
        fillcolor="rgba(255,0,0,0.1)",
        line=dict(color="Red", width=1),
        layer="below"
    )
    fig.add_annotation(
        x=3750000, y=60,
        text="DANGER ZONE",
        showarrow=False,
        font=dict(color="red", size=12)
    )
    return fig.to_json()
