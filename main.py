import requests
import xml.etree.ElementTree as ET
from urllib.parse import quote

CITY = "Coimbatore"

def get_weather():
    geo_url = "https://geocoding-api.open-meteo.com/v1/search"
    geo = requests.get(
        geo_url,
        params={"name": CITY, "count": 1},
        timeout=20
    )
    geo.raise_for_status()

    places = geo.json().get("results", [])
    if not places:
        return "Location not found"

    place = places[0]

    response = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={
            "latitude": place["latitude"],
            "longitude": place["longitude"],
            "current": "temperature_2m,relative_humidity_2m,apparent_temperature,weather_code",
            "timezone": "Asia/Kolkata"
        },
        timeout=20
    )
    response.raise_for_status()

    data = response.json()["current"]

    return (
        f"City: {place['name']}\n"
        f"Temperature: {data['temperature_2m']} °C\n"
        f"Feels Like: {data['apparent_temperature']} °C\n"
        f"Humidity: {data['relative_humidity_2m']}%"
    )


def get_news(query):
    url = (
        "https://news.google.com/rss/search?q="
        + quote(query)
        + "&hl=en-IN&gl=IN&ceid=IN:en"
    )

    response = requests.get(url, timeout=20)
    response.raise_for_status()

    root = ET.fromstring(response.content)
    items = root.findall("./channel/item")

    return [
        {
            "title": item.findtext("title", "No title"),
            "link": item.findtext("link", "")
        }
        for item in items[:2]
    ]


def main():
    weather = get_weather()

    international = get_news("world news")
    indian = get_news("India news")

    report = [
        "# Weather and News Report",
        "",
        "## Weather",
        weather,
        "",
        "## International Top 2 News"
    ]

    for i, news in enumerate(international, 1):
        report.append(f"{i}. [{news['title']}]({news['link']})")

    report.extend(["", "## Indian Top 2 News"])

    for i, news in enumerate(indian, 1):
        report.append(f"{i}. [{news['title']}]({news['link']})")

    with open("report.md", "w", encoding="utf-8") as file:
        file.write("\n".join(report))

    print("Report generated successfully!")
    print(weather)
    print("International news:", len(international))
    print("Indian news:", len(indian))


if __name__ == "__main__":
    main()