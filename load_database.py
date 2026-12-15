
import sqlite3
from pathlib import Path
import pandas as pd
from cities import CITIES, get_city_display_name


def load_database():
    with sqlite3.connect("weather_forecast.db") as conn:
        conn.execute("PRAGMA foreign_keys = ON")

        # Create the cities table
        conn.execute("""
            CREATE TABLE IF NOT EXISTS cities (
                city_id INTEGER PRIMARY KEY AUTOINCREMENT,
                city_key TEXT NOT NULL UNIQUE,
                name TEXT NOT NULL,
                state TEXT,
                country TEXT NOT NULL
            )
        """)

        # Create the weather forecasts table
        conn.execute("""
            CREATE TABLE IF NOT EXISTS weather_forecasts (
                forecast_id INTEGER PRIMARY KEY AUTOINCREMENT,
                city_id INTEGER NOT NULL,
                date TEXT NOT NULL,
                day TEXT NOT NULL,
                period TEXT NOT NULL,
                forecast TEXT,
                temperature_f REAL,
                feels_like_f REAL,
                wind_speed_mph REAL,
                wind_direction TEXT,
                humidity_pct REAL,
                dew_point_f REAL,
                visibility_mi REAL,
                precipitation_probability_pct REAL,
                rain_amount_in REAL,
                snow_amount_in REAL,
                FOREIGN KEY (city_id) REFERENCES cities(city_id)
            )
        """)

        # Insert or update cities
        for city_key, city in CITIES.items():
            result = conn.execute(
                "SELECT city_id FROM cities WHERE city_key = ?",
                (city_key,)
            )

            existing = result.fetchone()

            if existing:
                conn.execute("""
                    UPDATE cities
                    SET name = ?, state = ?, country = ?
                    WHERE city_id = ?
                """, (
                    city["name"],
                    city["state"],
                    city["country"],
                    existing[0]
                ))
            else:
                conn.execute("""
                    INSERT INTO cities (city_key, name, state, country)
                    VALUES (?, ?, ?, ?)
                """, (
                    city_key,
                    city["name"],
                    city["state"],
                    city["country"]
                ))

        # Find cleaned CSV files
        csv_files = Path(".").glob("*_weather_clean.csv")

        for csv_file in csv_files:
            city_key = csv_file.stem.replace("_weather_clean", "")

            # Check whether the city key is valid
            if city_key not in CITIES:
                print(
                    f"Error: Unknown city key in {csv_file.name}. "
                    "Skipping file."
                )
                continue

            city_info = CITIES[city_key]

            # Load the cleaned CSV file
            df = pd.read_csv(csv_file)

            # Check whether the CSV file is empty
            if df.empty:
                print(
                    f"Warning: {csv_file.name} is empty. Skipping file."
                )
                continue

            # Get the expected city display name
            expected_city = get_city_display_name(city_info)

            # Check whether the city column exists
            if "city" not in df.columns:
                print(
                    f"Error: Missing city column in {csv_file.name}. "
                    "Skipping file."
                )
                continue

            # Check each row and keep only records with the expected city name
            valid_rows = df["city"] == expected_city

            # Count records with an incorrect city name
            invalid_count = (~valid_rows).sum()

            # Skip records with an incorrect city name
            if invalid_count > 0:
                print(
                    f"Warning: {invalid_count} records in {csv_file.name} "
                    f"have an incorrect city name. Skipping those records."
                )

            # Keep only valid records
            df = df[valid_rows].copy()

            # Check whether any valid records remain
            if df.empty:
                print(
                    f"Warning: No valid records in {csv_file.name}. "
                    "Skipping file."
                )
                continue

            # Find the city_id
            result = conn.execute(
                "SELECT city_id FROM cities WHERE city_key = ?",
                (city_key,)
            )
            city_id = result.fetchone()[0]

            # Retrieve existing forecasts for this city
            result = conn.execute("""
                SELECT forecast_id, date, period
                FROM weather_forecasts
                WHERE city_id = ?
            """, (city_id,))

            existing_forecasts = {
                (row[1], row[2]): row[0]
                for row in result.fetchall()
            }

            update_rows = []
            insert_rows = []

            # Separate existing forecasts from new forecasts
            for row in df.itertuples(index=False):
                forecast_key = (row.date, row.period)

                forecast_values = (
                    row.day,
                    row.forecast,
                    row.temperature_f,
                    row.feels_like_f,
                    row.wind_speed_mph,
                    row.wind_direction,
                    row.humidity_pct,
                    row.dew_point_f,
                    row.visibility_mi,
                    row.precipitation_probability_pct,
                    row.rain_amount_in,
                    row.snow_amount_in
                )

                if forecast_key in existing_forecasts:
                    update_rows.append(
                        forecast_values + (existing_forecasts[forecast_key],)
                    )
                else:
                    insert_rows.append((
                        city_id,
                        row.date,
                        row.day,
                        row.period,
                        row.forecast,
                        row.temperature_f,
                        row.feels_like_f,
                        row.wind_speed_mph,
                        row.wind_direction,
                        row.humidity_pct,
                        row.dew_point_f,
                        row.visibility_mi,
                        row.precipitation_probability_pct,
                        row.rain_amount_in,
                        row.snow_amount_in
                    ))

            # Update existing forecast records in batches
            conn.executemany("""
                UPDATE weather_forecasts
                SET day = ?,
                    forecast = ?,
                    temperature_f = ?,
                    feels_like_f = ?,
                    wind_speed_mph = ?,
                    wind_direction = ?,
                    humidity_pct = ?,
                    dew_point_f = ?,
                    visibility_mi = ?,
                    precipitation_probability_pct = ?,
                    rain_amount_in = ?,
                    snow_amount_in = ?
                WHERE forecast_id = ?
            """, update_rows)

            # Insert new forecast records in batches
            conn.executemany("""
                INSERT INTO weather_forecasts (
                    city_id, date, day, period, forecast,
                    temperature_f, feels_like_f, wind_speed_mph,
                    wind_direction, humidity_pct, dew_point_f,
                    visibility_mi, precipitation_probability_pct,
                    rain_amount_in, snow_amount_in
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, insert_rows)

            added = len(insert_rows)
            updated = len(update_rows)

            print(
                f"{expected_city}: {added} added, {updated} updated."
            )


if __name__ == "__main__":
    load_database()
