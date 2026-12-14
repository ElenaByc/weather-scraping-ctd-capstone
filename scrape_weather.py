import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from datetime import datetime, timedelta
import argparse
from cities import CITIES


def scrape_weather(city_key):
    city = CITIES[city_key]
    output_file = f"{city_key}_weather_raw.csv"
    driver = webdriver.Chrome()

    try:
        driver.get(city["url"])

        table = WebDriverWait(driver, 30).until(
            EC.presence_of_element_located((By.ID, "wt-48"))
        )

        current_time = driver.find_element(By.ID, "wtct").text
        current_date = datetime.strptime(current_time, "%b %d, %Y at %I:%M:%S %p").date()

        # Extract days and time periods
        header_rows = table.find_elements(By.CSS_SELECTOR, "thead tr")
        day_cells = header_rows[0].find_elements(By.TAG_NAME, "th")
        period_cells = header_rows[1].find_elements(By.TAG_NAME, "th")

        days = []
        for cell in day_cells[1:]:
            days.extend([cell.text.strip()] * int(cell.get_attribute("colspan") or 1))

        periods = [cell.text.strip() for cell in period_cells[1:]]

        forecast_dates = []

        for day in days:
            days_ahead = (["Monday", "Tuesday", "Wednesday", "Thursday",
                        "Friday", "Saturday", "Sunday"].index(day)
                        - current_date.weekday()) % 7

            forecast_dates.append(current_date + timedelta(days=days_ahead))

        
        # Extract weather data
        rows = table.find_elements(By.CSS_SELECTOR, "tbody tr")
        weather_data = []

        for row in rows:
            label = row.find_element(By.TAG_NAME, "th").text.strip()

            if not label:
                continue

            cells = row.find_elements(By.TAG_NAME, "td")
            values = []

            for cell in cells:
                images = cell.find_elements(By.TAG_NAME, "img")

                if images:
                    value = images[0].get_attribute("title")
                else:
                    value = cell.text.strip()

                values.append(value)

            # for day, period, value in zip(days, periods, values):
            for date, day, period, value in zip(forecast_dates, days, periods, values):
                weather_data.append({
                    "city": city["name"],
                    "date": date,
                    "day": day,
                    "period": period,
                    "weather_metric": label,
                    "value": value
                })

        df = pd.DataFrame(weather_data)
        df.to_csv(output_file, index=False)

        print(f"Saved {len(df)} records to {output_file}")
        print(df.head(10))

    finally:
        driver.quit()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("city", choices=CITIES.keys())
    args = parser.parse_args()

    scrape_weather(args.city)
