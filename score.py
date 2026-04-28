import requests

API_KEY = "eyJvcmciOiI1YjNjZTM1OTc4NTExMTAwMDFjZjYyNDgiLCJpZCI6IjI1OTQ4ZjJmNjZlNDQ4ODlhZWQ4YmEyZDZhNDUwMWExIiwiaCI6Im11cm11cjY0In0="


def format_time(hours):
    h = int(hours)
    m = int((hours - h) * 60)
    return f"{h} hr {m} min"


def get_coordinates(place):
    try:
        url = "https://api.openrouteservice.org/geocode/search"
        params = {"api_key": API_KEY, "text": place}

        res = requests.get(url, params=params).json()

        if "features" not in res or len(res["features"]) == 0:
            return None

        return res["features"][0]["geometry"]["coordinates"]

    except:
        return None


def get_route(origin, destination):
    start = get_coordinates(origin)
    end = get_coordinates(destination)

    if not start or not end:
        return None

    url = "https://api.openrouteservice.org/v2/directions/driving-car/geojson"

    headers = {
        "Authorization": API_KEY,
        "Content-Type": "application/json"
    }

    body = {"coordinates": [start, end]}

    try:
        res = requests.post(url, json=body, headers=headers).json()

        if "features" not in res or len(res["features"]) == 0:
            return None

        route = res["features"][0]
        summary = route["properties"]["summary"]

        distance = summary["distance"] / 1000
        duration = summary["duration"] / 3600

        geometry = route["geometry"]["coordinates"]

        return distance, duration, geometry

    except:
        return None


def navigation_system(origin, destination, target_time):
    data = get_route(origin, destination)

    if not data:
        return "❌ Invalid location / API issue"

    distance, actual_time, geometry = data

    required_speed = distance / target_time

    if required_speed < 40:
        decision = "🟢 Comfortable"
        suggestion = "Drive normally"
    elif required_speed < 70:
        decision = "🟡 Moderate"
        suggestion = "Maintain steady speed"
    elif required_speed < 100:
        decision = "🟠 Risky"
        suggestion = "Take highway / avoid traffic"
    else:
        decision = "🔴 Not possible"
        suggestion = "Increase time"

    return {
        "distance": round(distance, 2),
        "actual_time": format_time(actual_time),
        "required_speed": round(required_speed, 2),
        "decision": decision,
        "suggestion": suggestion,
        "geometry": geometry
    }