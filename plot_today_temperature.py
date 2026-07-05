"""Open-Meteo의 오늘 시간별 기온을 그래프로 저장한다."""

from datetime import datetime
from io import BytesIO
import os
from pathlib import Path
import tempfile

# Vercel Functions의 프로젝트 파일시스템은 읽기 전용이므로 쓰기 가능한
# 임시 폴더에 Matplotlib 설정과 폰트 캐시를 저장한다.
os.environ.setdefault(
    "MPLCONFIGDIR", str(Path(tempfile.gettempdir()) / "weatherline-matplotlib")
)

import matplotlib

matplotlib.use("Agg")  # 화면이 없는 환경에서도 PNG를 생성한다.

import matplotlib.dates as mdates
import matplotlib.pyplot as plt

from open_meteo_today import fetch_today_weather


OUTPUT_FILE = Path(__file__).with_name("today_temperature.png")


def create_temperature_chart(data: dict) -> bytes:
    """시간별 기온 그래프를 PNG 바이트로 생성한다."""
    hourly = data["hourly"]
    times = [datetime.fromisoformat(value) for value in hourly["time"]]
    temperatures = hourly["temperature_2m"]
    unit = data["hourly_units"]["temperature_2m"]

    fig, ax = plt.subplots(figsize=(12, 6))
    ax.plot(
        times,
        temperatures,
        color="#e4572e",
        marker="o",
        markersize=4,
        linewidth=2,
        label="Temperature",
    )
    chart_bottom = min(temperatures) - 1.5
    ax.fill_between(
        times, temperatures, chart_bottom, alpha=0.12, color="#e4572e"
    )

    min_index = temperatures.index(min(temperatures))
    max_index = temperatures.index(max(temperatures))
    for index, label in ((min_index, "Min"), (max_index, "Max")):
        ax.annotate(
            f"{label} {temperatures[index]:.1f}{unit}",
            (times[index], temperatures[index]),
            xytext=(0, 12),
            textcoords="offset points",
            ha="center",
            fontweight="bold",
        )

    date_text = times[0].strftime("%Y-%m-%d")
    ax.set_title(f"Hourly Temperature ({date_text})", fontsize=15)
    ax.set_xlabel("Time")
    ax.set_ylabel(f"Temperature ({unit})")
    ax.set_xlim(times[0], times[-1])
    ax.set_ylim(chart_bottom, max(temperatures) + 2.5)
    ax.set_xticks(times[::2])
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%H:%M"))
    ax.grid(True, linestyle="--", alpha=0.35)
    ax.legend()
    fig.autofmt_xdate(rotation=45)
    fig.tight_layout()
    image = BytesIO()
    fig.savefig(image, format="png", dpi=150, bbox_inches="tight")
    plt.close(fig)
    return image.getvalue()


def save_temperature_chart(data: dict, output_file: Path = OUTPUT_FILE) -> Path:
    """시간별 기온 그래프를 PNG 파일로 저장한다."""
    output_file.write_bytes(create_temperature_chart(data))

    return output_file


if __name__ == "__main__":
    try:
        saved_file = save_temperature_chart(fetch_today_weather())
        print(f"그래프 저장 완료: {saved_file.resolve()}")
    except (RuntimeError, KeyError, TypeError, ValueError, OSError) as error:
        print(f"그래프를 만들지 못했습니다: {error}")
