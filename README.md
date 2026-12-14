# Weather Scraping Capstone

This project is part of the CTD Python for Data Analysis course.

## Project Description

The project uses Selenium to scrape weather forecast data from [Timeanddate](https://www.timeanddate.com/weather/) and Pandas to clean and transform the collected data.

The scraper supports multiple cities in the United States. Available cities and their URLs are defined in `cities.py`.

## Current Dataset

The scraper collects 48-hour weather forecasts organized into time periods rather than individual hourly observations.

Each forecast contains 7 periods and 11 weather metrics, resulting in 77 raw records per city.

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

The output filename is based on the selected city.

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

Both scripts require a city key as a command-line argument.

Available city keys are defined in `cities.py`:

- `san-francisco`
- `new-york`
- `los-angeles`

First, run the weather scraper:

```bash
python scrape_weather.py san-francisco
```

The script opens a Chrome browser, retrieves the weather forecast, and saves the raw data to `san-francisco_weather_raw.csv`.

Next, run the data cleaning and transformation script:

```bash
python clean_weather.py san-francisco
```

The script reads `san-francisco_weather_raw.csv`, cleans and transforms the data, and saves the result to `san-francisco_weather_clean.csv`.

Replace `san-francisco` with another available city key to scrape and process a different city.

## Future Work

The project will be expanded with:

- Storage of cleaned weather data in a SQLite database.
- Interactive visualizations and a dashboard using Streamlit.