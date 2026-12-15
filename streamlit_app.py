
import sqlite3
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from cities import CITIES, get_city_display_name


# Page configuration
st.set_page_config(
    page_title="Weather Forecast Dashboard",
    layout="wide"
)

# Database location
DB_PATH = Path(__file__).parent / "weather_forecast.db"


# Dashboard title and description
st.title("Weather Forecast Dashboard")

st.write(
    "Select one city to view its weather forecast, "
    "or choose multiple cities to compare their "
    "temperature, humidity, and wind speed."
)


# Load data from SQLite database
if not DB_PATH.exists():
    st.error(f"Database not found: {DB_PATH}")
    st.stop()

query = """
SELECT
    c.city_key,
    wf.date,
    wf.day,
    wf.period,
    wf.forecast,
    wf.temperature_f,
    wf.feels_like_f,
    wf.wind_speed_mph,
    wf.humidity_pct
FROM weather_forecasts AS wf
JOIN cities AS c
    ON wf.city_id = c.city_id
"""

with sqlite3.connect(DB_PATH) as connection:
    df = pd.read_sql_query(query, connection)

if df.empty:
    st.warning("No weather data found in the database.")
    st.stop()


# City selection
city_keys = list(CITIES.keys())

selected_cities = st.multiselect(
    "Select one or more cities",
    options=city_keys,
    default=["dublin-ca", "dublin-ireland"],
    format_func=lambda key: get_city_display_name(CITIES[key])
)

if len(selected_cities) < 1:
    st.info("Please select at least one city to view the forecast.")
    st.stop()


# Filter data for selected cities
comparison_df = df[df["city_key"].isin(selected_cities)].copy()

if comparison_df.empty:
    st.warning("No forecast data available for the selected cities.")
    st.stop()

comparison_df["city"] = comparison_df["city_key"].apply(
    lambda key: get_city_display_name(CITIES[key])
)

comparison_df["forecast_period"] = (
    comparison_df["date"].astype(str)
    + " - "
    + comparison_df["period"].astype(str)
)

comparison_df = comparison_df.sort_values(
    by=["date", "period"]
)

# City comparison
city_names = [
    get_city_display_name(CITIES[key])
    for key in selected_cities
]

if len(selected_cities) == 1:
    st.subheader("City Forecast")
    st.write(f"Weather forecast for **{city_names[0]}**")
else:
    st.subheader("City Comparison")
    st.write("Comparing: " + ", ".join(city_names))

# Temperature chart
temperature_title = (
    "Temperature"
    if len(selected_cities) == 1
    else "Temperature Comparison"
)
st.subheader(temperature_title)

temperature_chart = px.line(
    comparison_df,
    x="forecast_period",
    y="temperature_f",
    color="city",
    markers=True,
    title="Temperature by Forecast Period",
    labels={
        "forecast_period": "Forecast Date and Period",
        "temperature_f": "Temperature (°F)",
        "city": "City"
    }
)

st.plotly_chart(temperature_chart, width="stretch")

# Humidity chart
humidity_title = (
    "Humidity"
    if len(selected_cities) == 1
    else "Humidity Comparison"
)
st.subheader(humidity_title)

humidity_chart = px.line(
    comparison_df,
    x="forecast_period",
    y="humidity_pct",
    color="city",
    markers=True,
    title="Humidity by Forecast Period",
    labels={
        "forecast_period": "Forecast Date and Period",
        "humidity_pct": "Humidity (%)",
        "city": "City"
    }
)

st.plotly_chart(humidity_chart, width="stretch")

# Wind speed chart
wind_title = (
    "Wind Speed"
    if len(selected_cities) == 1
    else "Wind Speed Comparison"
)
st.subheader(wind_title)

wind_chart = px.line(
    comparison_df,
    x="forecast_period",
    y="wind_speed_mph",
    color="city",
    markers=True,
    title="Wind Speed by Forecast Period",
    labels={
        "forecast_period": "Forecast Date and Period",
        "wind_speed_mph": "Wind Speed (mph)",
        "city": "City"
    }
)

st.plotly_chart(wind_chart, width="stretch")

st.caption(
    "Weather data is loaded from the SQLite database. "
    "You can select one city or multiple cities for comparison."
)