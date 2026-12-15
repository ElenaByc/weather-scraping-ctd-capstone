# Weather Scraping Capstone

This project is part of the CTD Python for Data Analysis course.

## Project Description

The project uses Selenium to scrape weather forecast data from [Timeanddate](https://www.timeanddate.com/weather/) and Pandas to clean and transform the collected data. The cleaned data is stored in a SQLite database.

The scraper supports multiple cities. Available cities and their URLs are defined in `cities.py`.

## Current Dataset

The scraper collects 48-hour weather forecasts organized into time periods rather than individual hourly observations.

Each forecast contains 7 periods and 11 weather metrics, resulting in 77 raw records per city.

### Supported Cities

The following cities are currently supported:

- San Francisco, CA, USA (`san-francisco`)
- New York, NY, USA (`new-york`)
- Los Angeles, CA, USA (`los-angeles`)
- Dublin, CA, USA (`dublin-ca`)
- Dublin, Ireland (`dublin-ireland`)

Each city has a unique key used in filenames and database records.

### Weather Metrics

1. Forecast
2. Temperature
3. Feels Like
4. Wind Speed
5. Wind Direction
6. Humidity
7. Dew Point
8. Visibility
9. Probability of Precipitation
10. Amount of Rain
11. Amount of Snow

### Raw CSV Structure

The raw CSV file contains six columns:

- `city` — city name.
- `date` — forecast date.
- `day` — day of the week.
- `period` — time of day.
- `weather_metric` — weather characteristic.
- `value` — recorded value.

## Cleaned Dataset

The cleaning script (`clean_weather.py`) uses Pandas to clean and transform the raw weather data.

The cleaning process includes:

- Removing leading and trailing whitespace.
- Handling missing values and removing incomplete records.
- Removing duplicate records.
- Cleaning weather descriptions and wind direction values.
- Removing measurement units from numeric values.
- Converting numeric weather measurements to numeric data types.
- Reshaping the dataset from long format to wide format.
- Sorting forecast periods chronologically.

The cleaned dataset (`{city}_weather_clean.csv`) contains:

- 7 rows, one for each forecast period.
- 15 columns, including city, date, day, period, and 11 weather metrics.

The city column contains the full city display name, including state and country where applicable, to distinguish cities with the same name.

The output filename is based on the selected city key.

## SQLite Database

The project uses SQLite to store cleaned weather forecast data.

The database file is named `weather_forecast.db` and is created automatically when `load_database.py` runs.

The database contains two related tables:

### 1. `cities`

Stores information about supported cities.

| Column | Description |
|---|---|
| `city_id` | Primary key, automatically generated |
| `city_key` | Unique city identifier |
| `name` | City name |
| `state` | State or region (nullable) |
| `country` | Country name |

The `city_key` column is unique, so each city is stored only once.

### 2. `weather_forecasts`

Stores weather forecast records for all supported cities.

| Column | Description |
|---|---|
| `forecast_id` | Primary key, automatically generated |
| `city_id` | Foreign key referencing `cities.city_id` |
| `date` | Forecast date |
| `day` | Day of the week |
| `period` | Forecast period |
| `forecast` | Weather description |
| `temperature_f` | Temperature in Fahrenheit |
| `feels_like_f` | Feels-like temperature in Fahrenheit |
| `wind_speed_mph` | Wind speed in miles per hour |
| `wind_direction` | Wind direction |
| `humidity_pct` | Humidity percentage |
| `dew_point_f` | Dew point in Fahrenheit |
| `visibility_mi` | Visibility in miles |
| `precipitation_probability_pct` | Probability of precipitation |
| `rain_amount_in` | Rain amount in inches |
| `snow_amount_in` | Snow amount in inches |

Each forecast record references a city through `city_id`.

The database uses one shared `weather_forecasts` table for all cities rather than creating a separate table for each city.

### Database Loading and Updates

The `load_database.py` script loads cleaned CSV files into SQLite.

The loading process includes:

1. Creating the `cities` and `weather_forecasts` tables if they do not already exist.
2. Adding new cities or updating existing city information.
3. Finding cleaned CSV files in the project directory.
4. Checking whether each CSV contains the expected city name.
5. Skipping individual records with an incorrect city name while keeping valid records.
6. Loading valid forecast records into the database.

To avoid duplicate forecast records, the script checks whether a record already exists using the combination of:

- `city_id`
- `date`
- `period`

If a matching record exists, its weather information is updated.

If no matching record exists, a new forecast record is inserted.

Existing records for other dates, periods, and cities are preserved. The script does not delete existing forecast records during loading.

Running the loader again updates matching records without creating duplicates.

## Weather Forecast Dashboard

The project includes an interactive weather dashboard built with Streamlit and Plotly.

The dashboard reads weather forecast data directly from the SQLite database (`weather_forecast.db`) and provides three interactive visualizations:

- Temperature by forecast period.
- Humidity by forecast period.
- Wind speed by forecast period.

Users can select one city or multiple cities from the dropdown menu to view an individual forecast or compare weather conditions across cities.

By default, Dublin, CA, USA, and Dublin, Ireland, are selected to demonstrate the comparison feature. Although both cities share the same name, they are located in different countries and may have different weather conditions.

## Installation

Clone the repository:

```bash
git clone https://github.com/ElenaByc/weather-scraping-ctd-capstone.git
cd weather-scraping-ctd-capstone
```

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install the required dependencies:

```bash
pip install -r requirements.txt
```

## How to Run

### 1. Scrape Weather Data

Run the scraper with a city key as a command-line argument.

For example:

```bash
python scrape_weather.py san-francisco
```

The script opens a Chrome browser, retrieves the weather forecast, and saves the raw data to `san-francisco_weather_raw.csv`.

### 2. Clean and Transform Data

Run the cleaning script using the same city key:

```bash
python clean_weather.py san-francisco
```

The script reads `san-francisco_weather_raw.csv`, cleans and transforms the data, and saves the result to `san-francisco_weather_clean.csv`.

### 3. Load Data into SQLite

After scraping and cleaning the desired cities, run:

```bash
python load_database.py
```

The script finds all `*_weather_clean.csv` files in the project directory and loads their records into `weather_forecast.db`.

It automatically creates the database and tables if they do not already exist.

### 4. Run the Weather Dashboard

Make sure the SQLite database (`weather_forecast.db`) exists and contains weather forecast data.

Start the Streamlit application:

```bash
streamlit run streamlit_app.py
```

The dashboard will open in your web browser. If it does not open automatically, use the local URL displayed in the terminal.

### 5. Using the Dashboard

1. Use the **Select one or more cities** dropdown to choose the cities you want to view.
2. Select one city to explore its weather forecast.
3. Select multiple cities to compare their weather conditions.
4. The temperature, humidity, and wind speed charts update automatically based on your selection.
5. Scroll down to view all three charts.

## Dashboard Screenshots

### Dashboard Overview
The dashboard title, city selection menu, and temperature comparison.

![Dashboard Overview](dashboard_overview.png)

### Humidity Comparison
Humidity levels across the selected cities and forecast periods.

![Humidity Comparison](dashboard_humidity.png)

### Wind Speed Comparison
Wind speed across the selected cities and forecast periods.

![Wind Speed Comparison](dashboard_wind_speed.png)

## Possible Future Improvements

- Allow users to select which weather metrics they want to display on the dashboard.
- Add more visualization types for exploring weather data.
- Deploy the dashboard using Streamlit Community Cloud.