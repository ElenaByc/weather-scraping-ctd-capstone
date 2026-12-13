# Weather Scraping Capstone

This project is part of the CTD Python for Data Analysis course.

## Project Description

The project uses Selenium to scrape weather forecast data from [Timeanddate](https://www.timeanddate.com/weather/) and Pandas to clean and transform the collected data.

The current scraper collects the 48-hour weather forecast for **Dublin, California, USA**.

The forecast is organized into time periods rather than individual hourly observations.

## Current Dataset

The initial raw dataset contains:

- 7 forecast periods covering approximately 48 hours.
- 11 weather metrics collected for each period.
- 77 records in total.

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

### CSV Structure

The raw CSV file (`dublin_weather_raw.csv`) contains five columns:

- `city` — city name.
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

The cleaned dataset (`dublin_weather_clean.csv`) contains:

- 7 rows, one for each forecast period.
- 14 columns, including city, day, period, and 11 weather metrics.

Each row represents one forecast period, with weather metrics stored in separate columns.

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

First, run the weather scraper:

```bash
python scrape_weather.py
```

The script opens a Chrome browser, retrieves the weather forecast, and saves the raw data to `dublin_weather_raw.csv`.

Next, run the data cleaning and transformation script:

```bash
python clean_weather.py
```

The script reads `dublin_weather_raw.csv`, cleans and transforms the data, and saves the result to `dublin_weather_clean.csv`.

## Future Work

The project will be expanded with:

- Storage of cleaned weather data in a SQLite database.
- Interactive visualizations and a dashboard using Streamlit.