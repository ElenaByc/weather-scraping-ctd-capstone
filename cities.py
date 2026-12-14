CITIES = {
    "san-francisco": {
        "name": "San Francisco",
        "state": "CA",
        "country": "USA",
        "url": "https://www.timeanddate.com/weather/usa/san-francisco"
    },
    "new-york": {
        "name": "New York",
        "state": "NY",
        "country": "USA",
        "url": "https://www.timeanddate.com/weather/usa/new-york"
    },
    "los-angeles": {
        "name": "Los Angeles",
        "state": "CA",
        "country": "USA",
        "url": "https://www.timeanddate.com/weather/usa/los-angeles"
    },
    "dublin-ca": {
        "name": "Dublin",
        "state": "CA",
        "country": "USA",
        "url": "https://www.timeanddate.com/weather/@5344157"
    },
    "dublin-ireland": {
        "name": "Dublin",
        "state": None,
        "country": "Ireland",
        "url": "https://www.timeanddate.com/weather/ireland/dublin"
    },
}

def get_city_display_name(city):
    parts = [city["name"]]

    if city["state"]:
        parts.append(city["state"])

    parts.append(city["country"])

    return ", ".join(parts)