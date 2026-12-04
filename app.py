import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Airline Analytics Dashboard",
    page_icon="✈️",
    layout="wide"
)


# CUSTOM CSS
st.markdown("""
<style>

.stApp {
    background-color: #F4F7FB;
}

h1 {
    color: #102A43;
    font-weight: 800;
}

h2, h3 {
    color: #243B53;
}

/* KPI CARDS */
[data-testid="stMetric"] {
    background-color: white;
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #D9E2EC;
    box-shadow: 0px 2px 8px rgba(0,0,0,0.05);
}

/* SIDEBAR */
[data-testid="stSidebar"] {
    background-color: #102A43;
}

[data-testid="stSidebar"] * {
    color: white !important;
}

/* FILTER TAGS */
[data-baseweb="tag"] {
    background-color: #2874A6 !important;
    color: white !important;
}

[data-baseweb="tag"] * {
    color: white !important;
}

</style>
""", unsafe_allow_html=True)


df = pd.read_csv("flight_delays_cleaned.csv")
df['flight_date'] = pd.to_datetime(df['flight_date'])

# HEADER
st.title("✈️ Airline Operations Dashboard")
st.markdown(
    "##### Flight Performance | Delay Analysis | Airport Insights"
)

st.divider()

# FILTERS
st.sidebar.title("Dashboard Filters")

carriers = st.sidebar.multiselect(
    "Select Airline",
    sorted(df['carrier'].unique()),
    default=sorted(df['carrier'].unique())
)

origins = st.sidebar.multiselect(
    "Select Origin Airport",
    sorted(df['origin'].unique()),
    default=sorted(df['origin'].unique())
)

filtered_df = df[
    (df['carrier'].isin(carriers)) &
    (df['origin'].isin(origins))
].copy()

if filtered_df.empty:
    st.warning("No flights available for the selected filters.")
    st.stop()

# KPI SECTION
st.subheader("Key Performance Indicators")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Flights", f"{len(filtered_df):,}")
col2.metric("Cancelled Flights", f"{filtered_df['cancelled'].sum():,}")
col3.metric(
    "Avg Departure Delay",
    f"{filtered_df['dep_delay_min'].mean():.2f} min"
)
col4.metric(
    "Avg Arrival Delay",
    f"{filtered_df['arr_delay_min'].mean():.2f} min"
)

st.divider()

# AIRLINE PERFORMANCE
st.subheader("Airline Performance")

airline_delay = filtered_df.groupby('carrier')['dep_delay_min'].mean().reset_index()

fig1 = px.bar(
    airline_delay,
    x='carrier',
    y='dep_delay_min',
    color='carrier',
    title="Average Departure Delay by Airline",
    template="plotly_white"
)

st.plotly_chart(fig1, use_container_width=True)

# HOURLY DELAY
st.subheader("Hourly Flight Delay Analysis")

hourly = filtered_df.groupby('sched_dep_hour')['dep_delay_min'].mean().reset_index()

fig2 = px.line(
    hourly,
    x='sched_dep_hour',
    y='dep_delay_min',
    markers=True,
    template="plotly_white",
    title="Average Departure Delay by Hour"
)

st.plotly_chart(fig2, use_container_width=True)

# AIRPORT ANALYSIS
st.subheader("Airport Performance")

col1, col2 = st.columns(2)

with col1:
    origin = filtered_df.groupby('origin')['dep_delay_min'].mean().reset_index()
    fig3 = px.bar(
        origin, x='origin', y='dep_delay_min',
        title="Departure Delay by Origin",
        template="plotly_white"
    )
    st.plotly_chart(fig3, use_container_width=True)

with col2:
    dest = filtered_df.groupby('dest')['arr_delay_min'].mean().reset_index()
    fig4 = px.bar(
        dest, x='dest', y='arr_delay_min',
        title="Arrival Delay by Destination",
        template="plotly_white"
    )
    st.plotly_chart(fig4, use_container_width=True)

# CANCELLATION
st.subheader("Flight Cancellation Analysis")

cancellation = filtered_df['cancelled'].value_counts().reset_index()
cancellation.columns = ['Status', 'Flights']
cancellation['Status'] = cancellation['Status'].map({
    False: 'Not Cancelled',
    True: 'Cancelled'
})

fig5 = px.pie(
    cancellation,
    names='Status',
    values='Flights',
    hole=0.45,
    title="Flight Cancellation Distribution",
    template="plotly_white"
)

st.plotly_chart(fig5, use_container_width=True)

# DAY ANALYSIS
st.subheader("Weekly Flight Trends")

filtered_df['day_of_week'] = filtered_df['flight_date'].dt.day_name()

day_order = [
    'Monday', 'Tuesday', 'Wednesday',
    'Thursday', 'Friday', 'Saturday', 'Sunday'
]

day_data = filtered_df['day_of_week'].value_counts().reindex(day_order).reset_index()
day_data.columns = ['Day', 'Flights']

fig6 = px.bar(
    day_data,
    x='Day',
    y='Flights',
    title="Flights by Day of Week",
    template="plotly_white"
)

st.plotly_chart(fig6, use_container_width=True)

# DATA TABLE
st.subheader("Flight Data Explorer")
st.dataframe(filtered_df, use_container_width=True)

st.divider()

st.markdown(
    "<center>Airline Operations & Flight Delay Analysis | Data Analytics Portfolio Project</center>",
    unsafe_allow_html=True
)