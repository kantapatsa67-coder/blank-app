import json
import urllib.parse
import urllib.request
from pathlib import Path

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components


st.set_page_config(
    page_title="SkyGuard",
    page_icon="☁",
    layout="wide",
    initial_sidebar_state="collapsed",
)

@st.cache_data(show_spinner=False)
def load_locations():
    return json.loads(Path("th_locations.json").read_text(encoding="utf-8"))


PROVINCES = load_locations()

WEATHER_CODES = {
    0: ("☀️", "ฟ้าใส"),
    1: ("🌤️", "มีเมฆบางส่วน"),
    2: ("⛅", "มีเมฆมาก"),
    3: ("☁️", "มีเมฆเต็มท้องฟ้า"),
    45: ("🌫️", "มีหมอก"),
    48: ("🌫️", "หมอกน้ำแข็ง"),
    51: ("🌦️", "ฝนปรอย"),
    53: ("🌦️", "ฝนปรอย"),
    55: ("🌧️", "ฝนปรอยหนัก"),
    61: ("🌧️", "ฝนเล็กน้อย"),
    63: ("🌧️", "ฝนปานกลาง"),
    65: ("🌧️", "ฝนหนัก"),
    80: ("🌦️", "ฝนฟ้าคะนอง"),
    81: ("🌧️", "ฝนฟ้าคะนอง"),
    82: ("⛈️", "ฝนฟ้าคะนองรุนแรง"),
    95: ("⛈️", "พายุฝนฟ้าคะนอง"),
    96: ("⛈️", "พายุฝนฟ้าคะนอง"),
    99: ("⛈️", "พายุรุนแรง"),
}


@st.cache_data(ttl=900, show_spinner=False)
def fetch_weather(latitude, longitude):
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": "temperature_2m,relative_humidity_2m,apparent_temperature,is_day,precipitation,rain,weather_code,cloud_cover,pressure_msl,wind_speed_10m,wind_direction_10m",
        "hourly": "temperature_2m,precipitation_probability,precipitation,weather_code,relative_humidity_2m,wind_speed_10m",
        "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max,precipitation_sum,sunrise,sunset",
        "timezone": "Asia/Bangkok",
        "forecast_days": 7,
    }
    url = "https://api.open-meteo.com/v1/forecast?" + urllib.parse.urlencode(params)
    with urllib.request.urlopen(url, timeout=12) as response:
        return __import__("json").loads(response.read().decode("utf-8"))


def weather_icon(code):
    return WEATHER_CODES.get(code, ("🌤️", "มีเมฆ"))


st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Noto+Sans+Thai:wght@400;500;600;700;800&display=swap');
    html, body, [class*="css"] { font-family: 'Noto Sans Thai', sans-serif; }
    .stApp { background: #f4f7fb; color: #172b4d; }
    [data-testid="stHeader"] { background: transparent; }
    [data-testid="stSidebar"] { display: none; }
    .main { max-width: 1180px; margin: auto; }
    .block-container { max-width: 1180px; padding: 1.2rem 2rem 3rem; }
    .topbar {
        display: flex; align-items: center; justify-content: space-between;
        padding: 0.15rem 0 1.15rem; border-bottom: 1px solid #e7edf4;
        margin-bottom: 1.25rem;
    }
    .brand { display: flex; align-items: center; gap: 10px; font-size: 22px; font-weight: 800; color: #183153; }
    .brand-mark {
        width: 40px; height: 40px; border-radius: 12px; display: grid; place-items: center;
        background: linear-gradient(135deg,#176fe6,#38a9ff); color: white; font-size: 20px;
        box-shadow: 0 7px 18px rgba(30,115,217,.23);
    }
    .location-row { display: flex; gap: 8px; align-items: center; color: #64748b; font-size: 13px; }
    .live-dot { width: 8px; height: 8px; background: #30b47a; border-radius: 50%; box-shadow: 0 0 0 4px #dbf4e8; }
    .card {
        background: white; border: 1px solid #e8eef5; border-radius: 18px;
        box-shadow: 0 8px 24px rgba(28, 65, 105, .055); padding: 20px;
    }
    .hero {
        min-height: 258px; background: linear-gradient(135deg,#edf6ff 0%,#ddecff 55%,#eaf7ff 100%);
        border: 1px solid #dbeafa; border-radius: 22px; padding: 24px 28px; position: relative; overflow: hidden;
    }
    .hero:after {
        content: ""; position: absolute; width: 220px; height: 220px; border-radius: 50%;
        background: rgba(255,255,255,.38); right: -60px; bottom: -100px;
    }
    .hero-label { color: #5d7391; font-size: 14px; font-weight: 600; }
    .temperature { font-size: 68px; line-height: 1; letter-spacing: -5px; font-weight: 800; color: #17365c; margin: 12px 0 5px; }
    .condition { font-size: 19px; font-weight: 700; color: #3e5876; }
    .feels { color: #75869a; font-size: 13px; margin-top: 5px; }
    .hero-icon { position: absolute; right: 32px; top: 42px; font-size: 82px; filter: drop-shadow(0 12px 12px rgba(54,105,160,.12)); z-index: 2; }
    .metric-grid { display: grid; grid-template-columns: repeat(2,1fr); gap: 10px; margin-top: 24px; max-width: 420px; }
    .metric { display:flex; gap:8px; align-items:center; color:#64748b; font-size:13px; }
    .metric b { color:#284866; font-size:14px; }
    .section-title { font-size: 17px; font-weight: 800; color:#263f5a; margin: 1.25rem 0 .75rem; }
    .forecast-row { display:grid; grid-template-columns: repeat(7,1fr); gap:8px; }
    .day-card {
        background:white; border:1px solid #e8eef5; border-radius:14px; text-align:center;
        padding:13px 4px 11px; min-height:132px;
    }
    .day-card.today { background:#edf5ff; border-color:#b9d5f6; }
    .day-name { font-size:12px; color:#7a8ba0; font-weight:700; }
    .day-icon { font-size:28px; margin:10px 0 7px; }
    .day-temp { font-size:13px; color:#314f6c; font-weight:800; }
    .day-rain { font-size:11px; color:#5990c7; margin-top:6px; }
    .alert-card {
        display:flex; align-items:flex-start; gap:13px; background:#fff8e7; border:1px solid #f1ddb2;
        border-radius:15px; padding:16px; margin-bottom:12px;
    }
    .alert-icon { width:38px; height:38px; border-radius:10px; background:#f5ca58; display:grid; place-items:center; }
    .alert-title { font-size:14px; font-weight:800; color:#755a20; }
    .alert-copy { font-size:12px; color:#92753a; margin-top:3px; }
    .hour-row { display:flex; align-items:center; justify-content:space-between; gap:8px; }
    .hour-chip { text-align:center; min-width:64px; }
    .hour-time { color:#8291a3; font-size:11px; }
    .hour-icon { font-size:22px; margin:5px 0 3px; }
    .hour-temp { font-size:13px; font-weight:800; color:#314f6c; }
    .status-card { display:flex; align-items:center; justify-content:space-between; }
    div[data-testid="stSelectbox"] > div > div { background:white; border-radius:10px; }
    .stButton button { width:100%; border-radius:10px; border:1px solid #dde7f1; background:white; }
    </style>
    """,
    unsafe_allow_html=True,
)

top_left, top_right = st.columns([2.2, 1.8])
with top_left:
    st.markdown(
        '<div class="topbar"><div class="brand"><div class="brand-mark">☁</div>SkyGuard</div>'
        '<div class="location-row"><div class="live-dot"></div>เชื่อมต่ออัปเดตล่าสุด</div></div>',
        unsafe_allow_html=True,
    )
with top_right:
    province_names = [province["name"] for province in PROVINCES]
    province_name = st.selectbox("จังหวัด", province_names, index=province_names.index("กรุงเทพมหานคร"))
    province = next(item for item in PROVINCES if item["name"] == province_name)
    district_names = [district["name"] for district in province["districts"]]
    district_name = st.selectbox(
        "อำเภอ / เขต",
        district_names,
        index=0,
    )
    district = next(item for item in province["districts"] if item["name"] == district_name)

latitude, longitude = district["lat"], district["lon"]
location = f"{district_name} · {province_name}"

try:
    data = fetch_weather(latitude, longitude)
    current = data["current"]
    code = current["weather_code"]
    icon, condition = weather_icon(code)

    main_col, side_col = st.columns([2.05, 1], gap="large")
    with main_col:
        st.markdown(
            f"""
            <div class="hero">
              <div class="hero-label">{location} · สภาพอากาศตอนนี้</div>
              <div class="temperature">{round(current["temperature_2m"])}°</div>
              <div class="condition">{condition}</div>
              <div class="feels">รู้สึกเหมือน {round(current["apparent_temperature"])}°</div>
              <div class="hero-icon">{icon}</div>
              <div class="metric-grid">
                <div class="metric">💧 <span>ความชื้น <b>{current["relative_humidity_2m"]}%</b></span></div>
                <div class="metric">🌬️ <span>ลม <b>{round(current["wind_speed_10m"])} กม./ชม.</b></span></div>
                <div class="metric">☔ <span>ฝน <b>{current["precipitation"]} มม.</b></span></div>
                <div class="metric">◉ <span>ความกด <b>{round(current["pressure_msl"])} hPa</b></span></div>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown('<div class="section-title">พยากรณ์รายชั่วโมง</div>', unsafe_allow_html=True)
        hourly = data["hourly"]
        chips = []
        for i in range(0, 24, 3):
            hour_time = pd.Timestamp(hourly["time"][i]).strftime("%H:%M")
            h_icon, _ = weather_icon(hourly["weather_code"][i])
            chips.append(
                f'<div class="hour-chip"><div class="hour-time">{hour_time}</div>'
                f'<div class="hour-icon">{h_icon}</div>'
                f'<div class="hour-temp">{round(hourly["temperature_2m"][i])}°</div></div>'
            )
        st.markdown(
            '<div class="card"><div class="hour-row">' + "".join(chips) + "</div></div>",
            unsafe_allow_html=True,
        )

        st.markdown('<div class="section-title">พยากรณ์ 7 วัน</div>', unsafe_allow_html=True)
        daily = data["daily"]
        day_cards = []
        for i in range(7):
            date = pd.Timestamp(daily["time"][i])
            day_name = "วันนี้" if i == 0 else date.strftime("%a")
            d_icon, _ = weather_icon(daily["weather_code"][i])
            rain = round(daily["precipitation_probability_max"][i] or 0)
            day_cards.append(
                f'<div class="day-card {"today" if i == 0 else ""}">'
                f'<div class="day-name">{day_name}</div><div class="day-icon">{d_icon}</div>'
                f'<div class="day-temp">{round(daily["temperature_2m_min"][i])}° - {round(daily["temperature_2m_max"][i])}°</div>'
                f'<div class="day-rain">💧 {rain}%</div></div>'
            )
        st.markdown('<div class="forecast-row">' + "".join(day_cards) + "</div>", unsafe_allow_html=True)

    with side_col:
        st.markdown('<div class="section-title" style="margin-top:0">การแจ้งเตือน</div>', unsafe_allow_html=True)

        rain_probability = max(hourly["precipitation_probability"][:12])
        severe_codes = (80, 81, 82, 95, 96, 99)
        now = pd.Timestamp.now(tz="Asia/Bangkok").tz_localize(None)
        lead_alert = None
        for i, forecast_time_text in enumerate(hourly["time"]):
            forecast_time = pd.Timestamp(forecast_time_text)
            lead_hours = (forecast_time - now).total_seconds() / 3600
            forecast_code = hourly["weather_code"][i]
            probability = hourly["precipitation_probability"][i] or 0
            if 0 < lead_hours <= 3 and (
                forecast_code in severe_codes
                or (forecast_code in (80, 81, 82) and probability >= 60)
            ):
                lead_alert = (lead_hours, forecast_time, forecast_code, probability)
                break

        storm = lead_alert is not None or code in (95, 96, 99)

        if storm:
            if lead_alert:
                lead_hours, forecast_time, _, probability = lead_alert
                lead_text = f"คาดการณ์ล่วงหน้าประมาณ {max(1, round(lead_hours))} ชั่วโมง · โอกาส {round(probability)}%"
            else:
                lead_text = "กำลังเกิดหรืออยู่ใกล้พื้นที่ของคุณ"
            st.markdown(
                f"""
                <div class="alert-card">
                  <div class="alert-icon">⚡</div>
                  <div><div class="alert-title">พายุฝนฟ้าคะนองกระทันหัน</div>
                  <div class="alert-copy">{lead_text}<br>จัดเตรียมอุปกรณ์กันฝนและหลีกเลี่ยงพื้นที่โล่ง</div></div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                """
                <div class="alert-card" style="background:#effaf6;border-color:#bfe5d5">
                  <div class="alert-icon" style="background:#43bd87">✓</div>
                  <div><div class="alert-title" style="color:#34745a">ไม่มีการเตือนภัยรุนแรง</div>
                  <div class="alert-copy" style="color:#668977">สภาพอากาศอยู่ในเกณฑ์ปกติ</div></div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.markdown(
            """
            <div class="card">
              <div class="status-card">
                <div><b style="font-size:14px">แจ้งเตือนฝน/พายุ</b><br>
                <span style="font-size:12px;color:#8392a4">แจ้งเมื่อมีความเสี่ยง</span></div>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        notifications = st.toggle("เปิดการแจ้งเตือน", value=True)

        notification_config = json.dumps(
            {
                "enabled": notifications,
                "latitude": latitude,
                "longitude": longitude,
                "location": location,
            },
            ensure_ascii=False,
        )
        components.html(
            f"""
            <div style="font-family:sans-serif">
              <button id="enableAlerts" style="width:100%;padding:10px;border:0;border-radius:10px;background:#176fe6;color:white;font-weight:700;cursor:pointer">
                เปิดแจ้งเตือนบนเบราว์เซอร์
              </button>
              <div id="alertStatus" style="margin-top:8px;color:#718096;font-size:12px;text-align:center"></div>
            </div>
            <script>
              const config = {notification_config};
              const status = document.getElementById('alertStatus');
              const button = document.getElementById('enableAlerts');

              function setStatus(text) {{
                status.textContent = text;
              }}

              async function pollWeather() {{
                if (!config.enabled) return;
                if (!('Notification' in window) || Notification.permission !== 'granted') {{
                  setStatus('รออนุญาตการแจ้งเตือน');
                  return;
                }}
                try {{
                  const params = new URLSearchParams({{
                    latitude: config.latitude,
                    longitude: config.longitude,
                    hourly: 'precipitation_probability,weather_code',
                    timezone: 'Asia/Bangkok',
                    forecast_days: '2'
                  }});
                  const response = await fetch('https://api.open-meteo.com/v1/forecast?' + params);
                  const weather = await response.json();
                  const now = new Date();
                  const severe = [80,81,82,95,96,99];
                  for (let i = 0; i < weather.hourly.time.length; i++) {{
                    const forecast = new Date(weather.hourly.time[i]);
                    const lead = (forecast - now) / 3600000;
                    const code = weather.hourly.weather_code[i];
                    const probability = weather.hourly.precipitation_probability[i] || 0;
                    if (lead > 0 && lead <= 3 && (severe.includes(code) || (code >= 80 && code <= 82 && probability >= 60))) {{
                      const key = config.location + '-' + weather.hourly.time[i];
                      if (localStorage.getItem(key) !== 'sent') {{
                        new Notification('⚡ พายุฝนฟ้าคะนองใกล้ถึง', {{
                          body: config.location + ' · คาดการณ์ประมาณ ' + Math.max(1, Math.round(lead)) + ' ชั่วโมง',
                          tag: key
                        }});
                        localStorage.setItem(key, 'sent');
                      }}
                      setStatus('ตรวจพบพายุใน 3 ชั่วโมง · ติดตามการแจ้งเตือน');
                      return;
                    }}
                  }}
                  setStatus('ปกติ · ตรวจล่าสุดเมื่อ ' + now.toLocaleTimeString('th-TH'));
                }} catch (error) {{
                  setStatus('ไม่สามารถตรวจสอบข้อมูลได้');
                }}
              }}

              button.addEventListener('click', async () => {{
                if (!('Notification' in window)) {{
                  setStatus('เบราว์เซอร์นี้ไม่รองรับการแจ้งเตือน');
                  return;
                }}
                const permission = await Notification.requestPermission();
                if (permission === 'granted') {{
                  setStatus('เปิดการแจ้งเตือนแล้ว');
                  await pollWeather();
                }} else {{
                  setStatus('ผู้ใช้ปฏิเสธการแจ้งเตือน');
                }}
              }});

              if (config.enabled) pollWeather();
              setInterval(pollWeather, 15 * 60 * 1000);
            </script>
            """,
            height=95,
        )

        st.markdown('<div class="section-title">โอกาสเกิดฝน 12 ชั่วโมง</div>', unsafe_allow_html=True)
        rain_df = pd.DataFrame(
            {
                "โอกาสฝน (%)": hourly["precipitation_probability"][:12],
            },
            index=pd.to_datetime(hourly["time"][:12]).strftime("%H:%M"),
        )
        st.line_chart(rain_df, height=190, color="#57A3E8")

except Exception as error:
    st.error("ไม่สามารถโหลดข้อมูลสภาพอากาศได้ในขณะนี้")
    st.caption(f"รายละเอียด: {error}")
