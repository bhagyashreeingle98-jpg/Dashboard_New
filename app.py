# app.py - ULTRA-FAST DataSync Dashboard (30s deploy, instant load)
# Zero heavy deps. Pure numpy/pandas/plotly. No ML/models.

import streamlit as st
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(layout="wide", page_title="DataSync Fast Dashboard")

# Dark McKinsey Theme
st.markdown("""
<style>
.main {background-color: #0e1117;}
.stMetric {background: linear-gradient(90deg, #1f2937, #374151); color: white; border-radius: 12px;}
</style>
""", unsafe_allow_html=True)

# Generate 1000 rows instantly (no loops/delays)
@st.cache_data(ttl=300)
def get_data():
    np.random.seed(123)
    n = 1000
    df = pd.DataFrame({
        'Hour': range(n),
        'Error_Rate': np.clip(0.05 + 0.2 * np.sin(np.linspace(0, 10, n)) + np.random.normal(0, 0.02, n), 0.01, 0.35),
        'Latency_min': 1 + 4 * np.random.exponential(1, n),
        'Cost_k': 20 + 30 * np.random.lognormal(0, 0.3, n),
        'Health': np.clip(8 - 3 * np.abs(np.sin(np.linspace(0, 8, n))) + np.random.normal(0, 0.5, n), 1, 10),
        'Savings_Pot': 0,
        'Tech': np.random.choice(['Low', 'Med', 'High'], n, p=[0.2, 0.5, 0.3])
    })
    df['Savings_Pot'] = df['Cost_k'] * df['Error_Rate'] * 3.5  # Instant calc
    return df

df = get_data()

# Header
st.title("⚡ DataSync Analytics")
st.markdown("**Predictive Maintenance - E-com Silos**")

# KPIs - Instant compute
col1, col2, col3, col4 = st.columns(4)
col1.metric("Error Rate", f"{df['Error_Rate'].mean():.1%}", "↓1.2%")
col2.metric("Avg Latency", f"{df['Latency_min'].mean():.1f}min", "↓0.4min")
col3.metric("Total Savings", f"${df['Savings_Pot'].sum():,.0f}", "↑18%")
col4.metric("Health Score", f"{df['Health'].mean():.1f}/10", "↑0.6")

# Row 1: Charts (all <1s render)
col_left, col_right = st.columns(2)

with col_left:
    # Forecast Line (synthetic trend)
    recent = df.tail(168)  # Last 7 days
    next_24h = recent['Cost_k'].mean() * np.linspace(1, 0.88, 24)
    forecast_df = pd.DataFrame({
        'Hour': list(range(len(recent), len(recent)+24)),
        'Actual': recent['Cost_k'],
        'Forecast': next_24h
    })
    fig1 = px.line(forecast_df.tail(50), x='Hour', y=['Actual', 'Forecast'],
                   title="Cost Forecast (Next 24h)", markers=True)
    st.plotly_chart(fig1, use_container_width=True)

with col_right:
    # Health Gauge
    health = df['Health'].mean()
    fig_gauge = go.Figure(go.Indicator(
        mode="gauge+number",
        value=health,
        gauge={'axis': {'range': [0, 10]},
               'bar': {'color': "#4ade80" if health>7 else "#f59e0b" if health>5 else "#ef4444"},
               'steps': [{'range': [0,5],'color':'#ef4444'}, {'range':[5,7.5],'color':'#f59e0b'}, {'range':[7.5,10],'color':'#4ade80'}],
               'threshold': {'line': {'color': "white", 'width': 4}, 'thickness': 0.75, 'value': 8}}))
    fig_gauge.update_layout(title="System Health", height=300)
    st.plotly_chart(fig_gauge, use_container_width=True)

# Row 2: Scatter + Heatmap
col1r, col2r = st.columns(2)

with col1r:
    fig_scatter = px.scatter(df.sample(300), x='Error_Rate', y='Savings_Pot', 
                            color='Tech', size='Health',
                            title="Errors vs Savings", hover_data=['Latency_min'])
    st.plotly_chart(fig_scatter, use_container_width=True)

with col2r:
    corr_df = df[['Error_Rate', 'Latency_min', 'Cost_k', 'Health']].corr()
    fig_heatmap = px.imshow(corr_df, title="Metric Correlations", 
                           color_continuous_scale='RdBu_r', aspect="auto")
    st.plotly_chart(fig_heatmap, use_container_width=True)

# Bottom: Anomalies Table (top 10)
st.subheader("🚨 High-Risk Points")
high_risk = df[df['Error_Rate'] > df['Error_Rate'].quantile(0.9)].head(10)
st.dataframe(high_risk[['Hour', 'Error_Rate', 'Latency_min', 'Savings_Pot']], 
             use_container_width=True)

# Instant Insights
st.markdown("### 🎯 Key Insights")
st.success("
