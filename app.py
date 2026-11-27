import os
import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="FitLife Fitness Dashboard", layout="wide")


@st.cache_data
def load_data(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    if "date" in df.columns:
        df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.drop_duplicates().reset_index(drop=True)
    for col in df.select_dtypes(include=[np.number]).columns:
        if df[col].isnull().sum() > 0:
            df[col] = df[col].fillna(df[col].median())
    for col in df.select_dtypes(include=["object", "category"]).columns:
        if df[col].isnull().sum() > 0:
            df[col] = df[col].fillna(df[col].mode()[0])
    return df

csv_path = "health_fitness_dataset.csv" if os.path.exists("health_fitness_dataset.csv") else "sample_fitness.csv"

st.title("FitLife Health & Fitness Dashboard")
st.write("Interactive analysis of workouts, duration, intensity, calories burned, and health metrics.")

if not os.path.exists(csv_path):
    st.error("health_fitness_dataset.csv nahi mili. Check karein ke file isi folder mein ho.")
    st.stop()

df = load_data(csv_path)

# Sidebar Filters
st.sidebar.header("Filter Data")
activities = sorted(df["activity_type"].dropna().unique().tolist())
intensities = sorted(df["intensity"].dropna().unique().tolist())

selected_activities = st.sidebar.multiselect("Select Activity Type", activities, default=activities[:4])
selected_intensities = st.sidebar.multiselect("Select Intensity", intensities, default=intensities)

filtered_df = df.copy()
if selected_activities:
    filtered_df = filtered_df[filtered_df["activity_type"].isin(selected_activities)]
if selected_intensities:
    filtered_df = filtered_df[filtered_df["intensity"].isin(selected_intensities)]

if filtered_df.empty:
    st.warning("Koi data match nahi hua. Filters change karein.")
    st.stop()

# 4 Key KPIs
k1, k2, k3, k4 = st.columns(4)
k1.metric("Total Records", f"{len(filtered_df):,}")
k2.metric("Avg Calories Burned", f"{filtered_df['calories_burned'].mean():.1f}")
k3.metric("Avg Duration (mins)", f"{filtered_df['duration_minutes'].mean():.1f}")
k4.metric("Avg Daily Steps", f"{filtered_df['daily_steps'].mean():,.0f}")

st.divider()

# 5 Graphs
c1, c2 = st.columns(2)
with c1:
    fig1 = px.histogram(filtered_df, x="calories_burned", nbins=30, title="1. Calories Burned Distribution")
    st.plotly_chart(fig1, use_container_width=True)

with c2:
    act_df = filtered_df["activity_type"].value_counts().reset_index()
    act_df.columns = ["activity_type", "count"]
    fig2 = px.bar(act_df, x="activity_type", y="count", title="2. Sessions by Activity Type")
    st.plotly_chart(fig2, use_container_width=True)

c3, c4 = st.columns(2)
with c3:
    sample_df = filtered_df.sample(min(len(filtered_df), 2500), random_state=42)
    fig3 = px.scatter(
        sample_df,
        x="duration_minutes",
        y="calories_burned",
        color="intensity",
        title="3. Duration vs Calories Burned",
        opacity=0.65,
    )
    st.plotly_chart(fig3, use_container_width=True)

with c4:
    avg_cal = (
        filtered_df.groupby("activity_type", as_index=False)["calories_burned"]
        .mean()
        .sort_values("calories_burned", ascending=False)
    )
    fig4 = px.bar(avg_cal, x="activity_type", y="calories_burned", title="4. Average Calories by Activity")
    st.plotly_chart(fig4, use_container_width=True)

corr_cols = [
    c
    for c in [
        "age",
        "duration_minutes",
        "calories_burned",
        "daily_steps",
        "avg_heart_rate",
        "hours_sleep",
        "stress_level",
    ]
    if c in filtered_df.columns
]
fig5 = px.imshow(filtered_df[corr_cols].corr(), text_auto=".2f", title="5. Correlation Heatmap", aspect="auto")
st.plotly_chart(fig5, use_container_width=True)

# Key Findings
st.subheader("Key Findings")
st.write("- Workout duration barhne aur high intensity ke sath calories burned zyada hoti hain.")
st.write("- Mukhtalif activities ki average calorie burn mein clear farq hai.")
st.write("- Steps, heart rate, aur sleep se fitness patterns samajhne mein madad milti hai.")

# Raw Data Checkbox
if st.checkbox("Show Raw Data"):
    st.dataframe(filtered_df.head(300), use_container_width=True)