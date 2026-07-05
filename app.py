"""위치를 검색해 오늘 날씨와 기온 그래프를 보여주는 Flask 웹 앱."""

import base64
from datetime import datetime
from zoneinfo import ZoneInfo

from flask import Flask, render_template, request

from open_meteo_today import (
    WEATHER_DESCRIPTIONS,
    fetch_today_weather,
    search_location,
)
from plot_today_temperature import create_temperature_chart


# Vercel은 public/ 폴더를 CDN에서 루트 경로로 제공한다. 같은 설정으로
# 로컬 Flask 개발 서버에서도 /style.css를 사용할 수 있다.
app = Flask(__name__, static_folder="public", static_url_path="")


def build_page_data(location: dict, weather: dict) -> dict:
    """API 응답을 템플릿에서 쓰기 편한 형태로 변환한다."""
    hourly = weather["hourly"]
    rows = []
    for values in zip(
        hourly["time"],
        hourly["temperature_2m"],
        hourly["apparent_temperature"],
        hourly["relative_humidity_2m"],
        hourly["precipitation_probability"],
        hourly["weather_code"],
        hourly["wind_speed_10m"],
    ):
        time, temperature, feels_like, humidity, rain, code, wind = values
        rows.append(
            {
                "time": datetime.fromisoformat(time),
                "temperature": temperature,
                "feels_like": feels_like,
                "humidity": humidity,
                "rain": rain,
                "description": WEATHER_DESCRIPTIONS.get(code, "알 수 없음"),
                "wind": wind,
            }
        )

    now = datetime.now(ZoneInfo(location["timezone"]))
    current = min(rows, key=lambda row: abs(row["time"].hour - now.hour))
    chart = base64.b64encode(create_temperature_chart(weather)).decode("ascii")
    region_parts = [location.get("admin1"), location.get("country")]

    return {
        "location_name": location["name"],
        "region": " · ".join(part for part in region_parts if part),
        "date": rows[0]["time"].strftime("%Y년 %m월 %d일"),
        "current": current,
        "rows": rows,
        "chart": chart,
        "min_temperature": min(row["temperature"] for row in rows),
        "max_temperature": max(row["temperature"] for row in rows),
    }


@app.route("/", methods=["GET", "POST"])
def index():
    query = request.form.get("location", "서울") if request.method == "POST" else "서울"
    try:
        location = search_location(query)
        weather = fetch_today_weather(
            location["latitude"], location["longitude"], location["timezone"]
        )
        return render_template(
            "index.html", query=query, error=None, **build_page_data(location, weather)
        )
    except (RuntimeError, ValueError, KeyError, TypeError) as error:
        return render_template("index.html", query=query, error=str(error)), 400


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
