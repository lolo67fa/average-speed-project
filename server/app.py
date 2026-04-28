from flask import Flask, request, jsonify
from flask_cors import CORS
from pymongo import MongoClient
from datetime import datetime
import requests

app = Flask(__name__)
CORS(app)

# MongoDB
client = MongoClient("mongodb://localhost:27017/")
db = client["average_speed_db"]
collection = db["vehicles"]

# OpenWeatherMap API
API_KEY = "YOUR_API_KEY"

# Tabuk coordinates
LAT = 28.3998
LON = 36.5715

latest_result = {
    "plate": "Not detected",
    "point_a_time": "-",
    "point_b_time": "-",
    "elapsed_time": "-",
    "distance": "-",
    "speed": "-",
    "status": "-",
    "weather": {
        "temperature": "-",
        "wind_speed": "-",
        "condition": "-",
        "description": "-",
        "city": "-"
    }
}


def get_weather_data():
    try:
        url = "https://api.openweathermap.org/data/2.5/weather"

        params = {
            "lat": LAT,
            "lon": LON,
            "appid": OPENWEATHER_API_KEY,
            "units": "metric"
        }

        response = requests.get(url, params=params, timeout=10)
        data = response.json()

        if response.status_code != 200:
            print("❌ Weather API Status:", response.status_code)
            print("❌ Weather API Response:", data)

            return {
                "temperature": 30,
                "wind_speed": 4.2,
                "condition": "Clear",
                "description": "Demo Weather",
                "city": "Tabuk"
            }

        return {
            "temperature": data.get("main", {}).get("temp", "N/A"),
            "wind_speed": data.get("wind", {}).get("speed", "N/A"),
            "condition": data.get("weather", [{}])[0].get("main", "N/A"),
            "description": data.get("weather", [{}])[0].get("description", "N/A"),
            "city": data.get("name", "Tabuk")
        }

    except Exception as e:
        print("❌ Weather Exception:", e)

        return {
            "temperature": 30,
            "wind_speed": 4.2,
            "condition": "Clear",
            "description": "Demo Weather",
            "city": "Tabuk"
        }


@app.route("/process_car", methods=["POST"])
def process_car():
    global latest_result

    data = request.json or {}
    weather = get_weather_data()

    record = {
        "plate": data.get("plate", "-"),
        "point_a_time": data.get("point_a_time", "-"),
        "point_b_time": data.get("point_b_time", "-"),
        "elapsed_time": data.get("elapsed_time", "-"),
        "distance": data.get("distance", "-"),
        "speed": data.get("speed", "-"),
        "status": data.get("status", "-"),
        "weather": weather,
        "created_at": datetime.now()
    }

    collection.insert_one(record)

    latest_result = {
        "plate": record["plate"],
        "point_a_time": record["point_a_time"],
        "point_b_time": record["point_b_time"],
        "elapsed_time": record["elapsed_time"],
        "distance": record["distance"],
        "speed": record["speed"],
        "status": record["status"],
        "weather": record["weather"]
    }

    print("✅ Data saved to MongoDB with weather:", latest_result)

    return jsonify({"message": "Data saved with weather successfully"})


@app.route("/result", methods=["GET"])
def result():
    return jsonify(latest_result)


@app.route("/all_results", methods=["GET"])
def all_results():
    records = list(collection.find({}, {"_id": 0}))
    return jsonify(records)


if __name__ == "__main__":
    app.run(debug=True, port=5000)