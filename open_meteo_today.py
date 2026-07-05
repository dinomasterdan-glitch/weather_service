"""Open-Meteo에서 오늘의 시간별 날씨를 조회한다."""

import json
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import urlopen


API_URL = "https://api.open-meteo.com/v1/forecast"
GEOCODING_API_URL = "https://geocoding-api.open-meteo.com/v1/search"

# 기본 위치: 서울시청 근처. 다른 지역은 이 값을 변경하면 된다.
LATITUDE = 37.5665
LONGITUDE = 126.9780
TIMEZONE = "Asia/Seoul"

WEATHER_DESCRIPTIONS = {
    0: "맑음",
    1: "대체로 맑음",
    2: "부분적으로 흐림",
    3: "흐림",
    45: "안개",
    48: "상고대 안개",
    51: "약한 이슬비",
    53: "이슬비",
    55: "강한 이슬비",
    56: "약한 어는 이슬비",
    57: "강한 어는 이슬비",
    61: "약한 비",
    63: "비",
    65: "강한 비",
    66: "약한 어는 비",
    67: "강한 어는 비",
    71: "약한 눈",
    73: "눈",
    75: "강한 눈",
    77: "싸락눈",
    80: "약한 소나기",
    81: "소나기",
    82: "강한 소나기",
    85: "약한 눈 소나기",
    86: "강한 눈 소나기",
    95: "뇌우",
    96: "약한 우박을 동반한 뇌우",
    99: "강한 우박을 동반한 뇌우",
}


def _get_json(url: str, params: dict) -> dict:
    """GET 요청을 보내고 JSON 응답을 반환한다."""
    request_url = f"{url}?{urlencode(params)}"
    try:
        with urlopen(request_url, timeout=10) as response:
            return json.load(response)
    except HTTPError as error:
        raise RuntimeError(f"API 요청 실패 (HTTP {error.code})") from error
    except URLError as error:
        raise RuntimeError(f"네트워크 연결 실패: {error.reason}") from error


def search_location(query: str) -> dict:
    """장소 이름을 검색해 가장 관련도 높은 위치 정보를 반환한다."""
    normalized_query = query.strip()
    if len(normalized_query) < 2:
        raise ValueError("위치는 두 글자 이상 입력해 주세요.")

    is_korean = all("가" <= char <= "힣" for char in normalized_query)
    has_region_suffix = normalized_query.endswith(
        ("특별시", "광역시", "특별자치시", "특별자치도", "도", "시", "군", "구")
    )
    queries = [normalized_query]
    if is_korean and not has_region_suffix:
        # Open-Meteo는 '서울'보다 '서울특별시'처럼 행정구역명이 붙은
        # 한글 검색어를 더 정확히 찾는 경우가 있어 완성형 이름을 먼저 시도한다.
        queries = [
            f"{normalized_query}특별시",
            f"{normalized_query}광역시",
            f"{normalized_query}시",
            normalized_query,
        ]

    for search_query in queries:
        data = _get_json(
            GEOCODING_API_URL,
            {
                "name": search_query,
                "count": 1,
                "language": "ko",
                "format": "json",
            },
        )
        results = data.get("results", [])
        if results:
            return results[0]

    raise ValueError(f"'{normalized_query}'에 해당하는 위치를 찾지 못했습니다.")


def fetch_today_weather(
    latitude: float = LATITUDE,
    longitude: float = LONGITUDE,
    timezone: str = TIMEZONE,
) -> dict:
    """설정한 위치의 오늘 시간별 예보를 Open-Meteo에서 가져온다."""
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "hourly": (
            "temperature_2m,apparent_temperature,relative_humidity_2m,"
            "precipitation_probability,weather_code,wind_speed_10m"
        ),
        "timezone": timezone,
        "forecast_days": 1,
    }
    return _get_json(API_URL, params)


def print_hourly_weather(data: dict) -> None:
    """API 응답을 한 시간 간격의 표 형태로 출력한다."""
    hourly = data["hourly"]
    units = data["hourly_units"]

    print(f"위치: 위도 {data['latitude']}, 경도 {data['longitude']}")
    print(f"시간대: {data['timezone']}")
    print("-" * 89)
    print("시간              날씨              기온    체감    습도   강수확률   풍속")
    print("-" * 89)

    rows = zip(
        hourly["time"],
        hourly["weather_code"],
        hourly["temperature_2m"],
        hourly["apparent_temperature"],
        hourly["relative_humidity_2m"],
        hourly["precipitation_probability"],
        hourly["wind_speed_10m"],
    )

    for time, code, temperature, feels_like, humidity, rain_chance, wind_speed in rows:
        description = WEATHER_DESCRIPTIONS.get(code, f"알 수 없음({code})")
        formatted_time = time.replace("T", " ")
        print(
            f"{formatted_time:<17} {description:<16} "
            f"{temperature:>5.1f}{units['temperature_2m']:<2} "
            f"{feels_like:>5.1f}{units['apparent_temperature']:<2} "
            f"{humidity:>3}{units['relative_humidity_2m']:<2} "
            f"{rain_chance:>5}{units['precipitation_probability']:<2} "
            f"{wind_speed:>5.1f}{units['wind_speed_10m']}"
        )


if __name__ == "__main__":
    try:
        print_hourly_weather(fetch_today_weather())
    except (RuntimeError, KeyError, TypeError, ValueError) as error:
        print(f"날씨 정보를 불러오지 못했습니다: {error}")
