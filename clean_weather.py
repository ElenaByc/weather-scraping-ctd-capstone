
import pandas as pd
import argparse
from pathlib import Path
from cities import CITIES, get_city_display_name

def clean_weather(city_key):
    input_file = f"{city_key}_weather_raw.csv"
    output_file = f"{city_key}_weather_clean.csv"

    if not Path(input_file).exists():
        print(f"Error: Raw data file '{input_file}' not found.")
        return

    # Load the raw CSV file into a Pandas DataFrame
    df = pd.read_csv(input_file)

    # Replace the city name with its full display name
    city_name = get_city_display_name(CITIES[city_key])
    df["city"] = city_name

    # Verify that Pandas recognizes the CSV text columns as str.
    # Testing confirms that include="str" selects all six columns.
    print("Column dtypes:")
    print(df.dtypes)

    print("\nColumns selected by include='str':")
    print(df.select_dtypes(include="str").columns.tolist())

    # Display the original dataset statistics before cleaning
    print()
    print("BEFORE CLEANING")
    print(f"Number of records: {len(df)}")
    print(f"Missing values:\n{df.isnull().sum()}")
    print(f"Duplicate rows: {df.duplicated().sum()}")

    # Create a copy so the original DataFrame remains unchanged
    clean_df = df.copy()

    # Remove leading and trailing whitespace from text columns
    for column in clean_df.select_dtypes(include="str").columns:
        clean_df[column] = clean_df[column].str.strip()

    # Replace empty strings with missing values
    clean_df = clean_df.replace("", pd.NA)

    # Remove rows with missing values in required columns
    required_columns = [
        "city", "date", "day", "period", "weather_metric", "value"
    ]
    clean_df = clean_df.dropna(subset=required_columns)

    # Remove duplicate records
    clean_df = clean_df.drop_duplicates()

    # Define numeric weather metrics and their output column names
    numeric_metrics = {
        "Temperature": ("temperature_f", "°F"),
        "Feels Like": ("feels_like_f", "°F"),
        "Wind Speed": ("wind_speed_mph", "mph"),
        "Humidity": ("humidity_pct", "%"),
        "Dew Point": ("dew_point_f", "°F"),
        "Visibility": ("visibility_mi", "mi"),
        "Probability of Precipitation": (
            "precipitation_probability_pct", "%"
        ),
        "Amount of Rain": ("rain_amount_in", '"'),
        "Amount of Snow": ("snow_amount_in", '"')
    }

    # Remove measurement units from numeric weather values
    for metric, (column_name, unit) in numeric_metrics.items():
        mask = clean_df["weather_metric"] == metric

        clean_df.loc[mask, "value"] = (
            clean_df.loc[mask, "value"]
            .str.replace(unit, "", regex=False)
            .str.strip()
        )

    # Keep only valid compass directions in wind direction values
    wind_mask = clean_df["weather_metric"] == "Wind Direction"
    
    extracted_directions = clean_df.loc[wind_mask, "value"].str.extract(
        r"\b(NNE|ENE|ESE|SSE|SSW|WSW|WNW|NNW|N|NE|SE|S|SW|NW|E|W)\b",
        expand=False
    )

    # Check for wind direction values that could not be recognized
    invalid_directions = extracted_directions.isna()

    if invalid_directions.any():
        print("Warning: Unrecognized wind direction values:")
        print(clean_df.loc[wind_mask, "value"][invalid_directions].tolist())

    clean_df.loc[wind_mask, "value"] = extracted_directions

    # Clean forecast descriptions:
    # Remove a hidden soft hyphen found in the scraped text,
    # correct a spelling error, and remove trailing periods.
    forecast_mask = clean_df["weather_metric"] == "Forecast"
    clean_df.loc[forecast_mask, "value"] = (
        clean_df.loc[forecast_mask, "value"]
        .str.replace("\xad", "", regex=False)
        .str.replace("Scatterred", "Scattered", regex=False)
        .str.rstrip(".")
    )

    # Map weather metric names to descriptive column names
    clean_df["metric_column"] = clean_df["weather_metric"].map(
        {
            "Forecast": "forecast",
            "Wind Direction": "wind_direction",
            **{metric: column for metric, (column, unit)
               in numeric_metrics.items()}
        }
    )

    # Reshape the data so each forecast period occupies one row
    wide_df = clean_df.pivot(
        index=["city", "date", "day", "period"],
        columns="metric_column",
        values="value"
    ).reset_index()

    # Remove the technical name inherited from the pivot operation
    wide_df.columns.name = None

    # Convert numeric weather columns from strings to numeric types
    numeric_columns = [
        column for column, unit in numeric_metrics.values()
    ]

    for column in numeric_columns:
        wide_df[column] = pd.to_numeric(wide_df[column], errors="coerce")

    # Sort forecast periods in chronological order
    period_order = ["Night", "Morning", "Afternoon", "Evening"]

    wide_df["period"] = pd.Categorical(
        wide_df["period"], categories=period_order, ordered=True
    )

    wide_df = wide_df.sort_values(
        ["date", "period"]
    ).reset_index(drop=True)

    # Display the cleaned dataset statistics
    print("\nAFTER CLEANING")
    print(f"Number of records: {len(wide_df)}")
    print(f"Missing values:\n{wide_df.isnull().sum()}")
    print(f"Duplicate rows: {wide_df.duplicated().sum()}")
    print("\nCleaned dataset:")
    print(wide_df.to_string(index=False))

    # Save the cleaned and transformed dataset to a new CSV file
    wide_df.to_csv(output_file, index=False)

    print(f"\nSaved {len(wide_df)} records to {output_file}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("city", choices=CITIES.keys())
    args = parser.parse_args()

    clean_weather(args.city)
