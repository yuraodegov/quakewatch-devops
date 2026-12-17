"""Helpers for QuakeWatch: USGS API queries, graph rendering and template filters."""
import io
from collections import defaultdict
from datetime import datetime, timedelta

import matplotlib.pyplot as plt
import requests

USGS_URL = "https://earthquake.usgs.gov/fdsnws/event/1/query"
# Seconds to wait for the USGS API before giving up (avoids hanging workers)
USGS_TIMEOUT = 10

# Country configuration
COUNTRIES = {
    "Tel Aviv, Israel": {"lat": 32.0853, "lon": 34.7818, "radius": 100},
    "United States (California)": {"lat": 36.7783, "lon": -119.4179, "radius": 300},
    "Japan": {"lat": 36.2048, "lon": 138.2529, "radius": 300},
    "Indonesia": {"lat": -0.7893, "lon": 113.9213, "radius": 300},
    "Chile": {"lat": -35.6751, "lon": -71.5430, "radius": 300}
}


def _count_by_day(data):
    """Count earthquake events per UTC day in a USGS GeoJSON response."""
    counts_by_day = defaultdict(int)
    for feature in data.get('features', []):
        timestamp = feature.get('properties', {}).get('time')
        if timestamp:
            event_date = datetime.utcfromtimestamp(timestamp / 1000).date()
            counts_by_day[event_date] += 1
    return counts_by_day


def _show_message(text):
    """Draw a centered text message instead of a chart."""
    plt.text(0.5, 0.5, text, horizontalalignment='center',
             verticalalignment='center', fontsize=14)
    plt.axis('off')


def generate_graph(days, lat, lon, radius, title_suffix=""):
    """Return a PNG (BytesIO) bar chart of daily earthquake counts around a point."""
    start_time = (datetime.utcnow() - timedelta(days=days)).strftime('%Y-%m-%d')
    params = {
        'format': 'geojson',
        'latitude': lat,
        'longitude': lon,
        'maxradiuskm': radius,
        'starttime': start_time
    }
    response = requests.get(USGS_URL, params=params, timeout=USGS_TIMEOUT)

    plt.figure(figsize=(10, 5))
    if response.status_code != 200:
        _show_message("Error fetching data")
    else:
        counts_by_day = _count_by_day(response.json())
        days_list = sorted(counts_by_day.keys())
        counts = [counts_by_day[day] for day in days_list]

        if days_list:
            plt.bar(days_list, counts)
            plt.xlabel('Date')
            plt.ylabel('Number of Earthquakes')
            plt.title(f'Earthquakes in Last {days} Days {title_suffix}')
            plt.xticks(rotation=45)
            plt.tight_layout()
        else:
            _show_message("No earthquake data available")

    img = io.BytesIO()
    plt.savefig(img, format='png')
    plt.close()
    img.seek(0)
    return img


def get_top_earthquakes(limit=5):
    """Return the strongest earthquakes worldwide in the last 30 days."""
    start_time = (datetime.utcnow() - timedelta(days=30)).strftime('%Y-%m-%d')
    params = {
        'format': 'geojson',
        'starttime': start_time,
        'minmagnitude': 1
    }
    response = requests.get(USGS_URL, params=params, timeout=USGS_TIMEOUT)
    top_events = []
    if response.status_code == 200:
        data = response.json()
        events = data.get('features', [])
        events = sorted(events, key=lambda f: f.get('properties', {}).get('mag', 0), reverse=True)
        top_events = events[:limit]
    return top_events


def get_last_earthquake():
    """Return the most recent earthquake worldwide in the last 30 days, or None."""
    start_time = (datetime.utcnow() - timedelta(days=30)).strftime('%Y-%m-%d')
    params = {
        'format': 'geojson',
        'starttime': start_time,
        'minmagnitude': 1
    }
    response = requests.get(USGS_URL, params=params, timeout=USGS_TIMEOUT)
    last_event = None
    if response.status_code == 200:
        data = response.json()
        events = data.get('features', [])
        events = sorted(events, key=lambda f: f.get('properties', {}).get('time', 0), reverse=True)
        if events:
            last_event = events[0]
    return last_event


def timestamp_to_str(ts):
    """Jinja2 filter: convert a USGS timestamp in milliseconds to a UTC date string."""
    return datetime.utcfromtimestamp(ts / 1000).strftime('%Y-%m-%d %H:%M:%S')
