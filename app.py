import os
import requests
import streamlit as st
from PIL import Image
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv(override=True)

def get_secret(key_name):
    try:
        if key_name in st.secrets:
            return str(st.secrets[key_name]).strip()
    except Exception:
        pass
    return os.getenv(key_name, "").strip()

@st.cache_resource
def get_ai_client():
    return genai.Client(api_key=get_secret("GEMINI_API_KEY"))

@st.cache_data(ttl=600)
def fetch_live_weather(search_query):
    geo_url = "".join(["https://", "geocoding-api.", "open-meteo.com", "/v1/search"])
    geo_res = requests.get(geo_url, params={"name": search_query, "count": 5, "language": "en", "format": "json"}, timeout=5).json()
    if not geo_res.get("results"):
        return None
    results = geo_res["results"]
    loc = next((r for r in results if r.get("country_code") == "IN"), results[0])
    w_url = "".join(["https://", "api.", "open-meteo.com", "/v1/forecast"])
    w_params = {
        "latitude": loc["latitude"],
        "longitude": loc["longitude"],
        "current": "temperature_2m,relative_humidity_2m,wind_speed_10m,precipitation",
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_probability_max",
        "timezone": "auto",
        "forecast_days": 5
    }
    w_res = requests.get(w_url, params=w_params, timeout=5).json()
    return loc, w_res

@st.cache_data(ttl=1800)
def ask_gemini_cached(prompt_text):
    client = get_ai_client()
    res = client.models.generate_content(model="gemini-3.5-flash-lite", contents=prompt_text)
    return res.text

st.set_page_config(page_title="ਪੰਜਾਬ ਖੇਤੀਬਾੜੀ ਤੇ ਮੌਸਮ AI", page_icon="🌾", layout="wide")
st.title("🌾 ਪੰਜਾਬ ਖੇਤੀਬਾੜੀ, ਲਾਈਵ ਮੌਸਮ, ਮੰਡੀ ਭਾਅ ਅਤੇ AI ਡਾਕਟਰ")

PUNJAB_DISTRICTS = [
    "Ludhiana (ਲੁਧਿਆਣਾ)", "Amritsar (ਅੰਮ੍ਰਿਤਸਰ)", "Jalandhar (ਜਲੰਧਰ)",
    "Patiala (ਪਟਿਆਲਾ)", "Bathinda (ਬਠਿੰਡਾ)", "Moga (ਮੋਗਾ)",
    "Sangrur (ਸੰਗਰੂਰ)", "Barnala (ਬਰਨਾਲਾ)", "Mansa (ਮਾਨਸਾ)",
    "Firozpur (ਫ਼ਿਰੋਜ਼ਪੁਰ)", "Fazilka (ਫ਼ਾਜ਼ਿਲਕਾ)", "Muktsar (ਮੁਕਤਸਰ)",
    "Faridkot (ਫ਼ਰੀਦਕੋਟ)", "Tarn Taran (ਤਰਨ ਤਾਰਨ)", "Gurdaspur (ਗੁਰਦਾਸਪੁਰ)",
    "Pathankot (ਪਠਾਨਕੋਟ)", "Hoshiarpur (ਹੁਸ਼ਿਆਰਪੁਰ)", "Kapurthala (ਕਪੂਰਥਲਾ)",
    "Nawanshahr (ਨਵਾਂਸ਼ਹਿਰ)", "Rupnagar (ਰੋਪੜ)", "Mohali (ਮੋਹਾਲੀ)",
    "Fatehgarh Sahib (ਫ਼ਤਿਹਗੜ੍ਹ ਸਾਹਿਬ)", "Malerkotla (ਮਲੇਰਕੋਟਲਾ)"
]

tab1, tab2, tab3, tab4 = st.tabs([
    "🌦️ ਲਾਈਵ ਮੌਸਮ",
    "🌿 ਫ਼ਸਲ ਫੋਟੋ ਜਾਂਚ",
    "🏪 ਮੰਡੀ ਭਾਅ (Mandi Rates)",
    "🎙️ ਬੋਲ ਕੇ ਪੁੱਛੋ (Voice AI)"
])

with tab1:
    st.subheader("🌦️ ਕਿਸੇ ਵੀ ਪਿੰਡ, ਸ਼ਹਿਰ ਜਾਂ ਪਿੰਨ ਕੋਡ ਦਾ ਸਿੱਧਾ ਤੇਜ਼ ਮੌਸਮ")
    col_s1, col_s2 = st.columns([2, 1])
    typed_location = col_s1.text_input("🔍 ਪਿੰਡ, ਸ਼ਹਿਰ ਜਾਂ ਪਿੰਨ ਕੋਡ ਲਿਖੋ:", placeholder="ਜਿਵੇਂ: Raikot, Jagraon, Samrala, 141001...")
    quick_district = col_s2.selectbox("ਜਾਂ ਜ਼ਿਲ੍ਹਾ ਚੁਣੋ:", ["-- ਕੋਈ ਨਹੀਂ --"] + PUNJAB_DISTRICTS)

    if typed_location.strip():
        search_query = typed_location.strip()
    elif quick_district != "-- ਕੋਈ ਨਹੀਂ --":
        search_query = quick_district.split(" (")[0].strip()
    else:
        search_query = "Ludhiana"

    try:
        data = fetch_live_weather(search_query)
        if data:
            loc, w_res = data
            curr, daily = w_res["current"], w_res["daily"]
            full_place = f"{loc['name']}, {loc.get('admin1', '')}, {loc.get('country', '')}"
            st.success(f"⚡ ਲਾਈਵ ਮੌਸਮ: **{full_place}**")
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("🌡️ ਤਾਪਮਾਨ", f"{curr['temperature_2m']} °C")
            c2.metric("💧 ਨਮੀ", f"{curr['relative_humidity_2m']} %")
            c3.metric("💨 ਹਵਾ", f"{curr['wind_speed_10m']} km/h")
            c4.metric("🌧️ ਮੀਂਹ", f"{curr['precipitation']} mm")

            f_list = []
            for i in range(len(daily["time"])):
                f_list.append({
                    "ਤਾਰੀਖ਼": daily["time"][i],
                    "ਵੱਧ ਤਾਪਮਾਨ (°C)": daily["temperature_2m_max"][i],
                    "ਘੱਟ ਤਾਪਮਾਨ (°C)": daily["temperature_2m_min"][i],
                    "ਮੀਂਹ ਦੀ ਸੰਭਾਵਨਾ": f"{daily['precipitation_probability_max'][i]}%"
                })
            st.table(f_list)
        else:
            st.warning(f"⚠️ '{search_query}' ਨਹੀਂ ਮਿਲਿਆ। ਸਹੀ ਸਪੈਲਿੰਗ ਜਾਂ ਪਿੰਨ ਕੋਡ ਲਿਖੋ।")
    except Exception as e:
        st.error(f"ਐਰਰ: {e}")

with tab2:
    st.subheader("🌿 ਫ਼ਸਲ ਦੇ ਪੱਤੇ ਦੀ ਫੋਟੋ ਤੋਂ ਬਿਮਾਰੀ ਪਛਾਣੋ")
    uploaded_img = st.file_uploader("ਫੋਟੋ ਅਪਲੋਡ ਕਰੋ:", type=["jpg", "jpeg", "png"])
    extra_note = st.text_input("ਹੋਰ ਵੇਰਵਾ (ਵਿਕਲਪਿਕ):")
    if uploaded_img is not None:
        img = Image.open(uploaded_img)
        st.image(img, width=300)
        if st.button("🔬 ਜਾਂਚ ਕਰੋ"):
            try:
                client = get_ai_client()
                prompt_img = f"ਤੁਸੀਂ ਖੇਤੀਬਾੜੀ ਵਿਗਿਆਨੀ ਹੋ। ਫੋਟੋ ਦੇਖ ਕੇ ਪੰਜਾਬੀ ਵਿੱਚ ਫ਼ਸਲ, ਬਿਮਾਰੀ ਅਤੇ ਇਲਾਜ ਦੱਸੋ। {extra_note}"
                res = client.models.generate_content(model="gemini-3.5-flash-lite", contents=[img, prompt_img])
                st.info(res.text)
            except Exception as e:
                st.error(f"ਐਰਰ: {e}")

with tab3:
    st.subheader("🏪 ਪੰਜਾਬ ਦੀਆਂ ਸਾਰੀਆਂ ਮੰਡੀਆਂ ਦੇ ਭਾਅ ਅਤੇ AI ਜਾਣਕਾਰੀ")
    col1, col2 = st.columns(2)
    custom_mandi = col1.text_input("🔍 ਮੰਡੀ ਦਾ ਨਾਮ ਖੁਦ ਲਿਖੋ:", placeholder="ਜਿਵੇਂ Khanna, Jagraon, Doraha")
    mandi_city = col1.selectbox("ਜਾਂ ਸੂਚੀ ਵਿੱਚੋਂ ਮੰਡੀ ਚੁਣੋ:", PUNJAB_DISTRICTS)
    crop_name = col2.selectbox("ਫ਼ਸਲ ਚੁਣੋ:", [
        "ਕਣਕ (Wheat)", "ਝੋਨਾ / ਬਾਸਮਤੀ (Paddy/Basmati)", "ਸਰ੍ਹੋਂ (Mustard)",
        "ਨਰਮਾ / ਕਪਾਹ (Cotton)", "ਮੱਕੀ (Maize)", "ਆਲੂ (Potato)",
        "ਪਿਆਜ਼ (Onion)", "ਟਮਾਟਰ (Tomato)", "ਗੰਨਾ (Sugarcane)", "ਮੂੰਗੀ / ਦਾਲਾਂ (Pulses)"
    ])
    final_mandi = custom_mandi.strip() if custom_mandi.strip() else mandi_city

    if st.button("📊 ਮੰਡੀ ਭਾਅ ਅਤੇ ਸਲਾਹ ਦੇਖੋ"):
        try:
            m_prompt = f"ਤੁਸੀਂ ਪੰਜਾਬ ਖੇਤੀਬਾੜੀ ਮੰਡੀ ਵਿਸ਼ਲੇਸ਼ਕ ਹੋ। {final_mandi} ਮੰਡੀ ਵਿੱਚ {crop_name} ਦੇ ਮੌਜੂਦਾ MSP / ਅੰਦਾਜ਼ਨ ਮੰਡੀ ਭਾਅ (ਪ੍ਰਤੀ ਕੁਇੰਟਲ) ਅਤੇ ਮਾਰਕੀਟ ਰੁਝਾਨ ਬਾਰੇ ਆਮ ਪੰਜਾਬੀ ਵਿੱਚ ਜਾਣਕਾਰੀ ਦਿਓ।"
            st.info(ask_gemini_cached(m_prompt))
        except Exception as e:
            st.error(f"ਐਰਰ: {e}")

with tab4:
    st.subheader("🎙️ ਪੰਜਾਬੀ ਵਿੱਚ ਬੋਲ ਕੇ ਜਾਂ ਲਿਖ ਕੇ ਸਵਾਲ ਪੁੱਛੋ")
    audio_val = st.audio_input("🎤 ਮਾਈਕ ਦਬਾ ਕੇ ਆਪਣਾ ਸਵਾਲ ਪੰਜਾਬੀ ਵਿੱਚ ਬੋਲੋ:")
    if audio_val is not None:
        if st.button("🔊 ਆਵਾਜ਼ ਦਾ ਜਵਾਬ ਲਓ"):
            try:
                client = get_ai_client()
                audio_bytes = audio_val.read()
                res = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=[
                        types.Part.from_bytes(data=audio_bytes, mime_type="audio/wav"),
                        "ਕਿਸਾਨ ਨੇ ਪੰਜਾਬੀ ਵਿੱਚ ਇਹ ਸਵਾਲ ਪੁੱਛਿਆ ਹੈ। ਪਹਿਲਾਂ ਸਵਾਲ ਲਿਖੋ ਅਤੇ ਫਿਰ ਆਮ ਤੇ ਸਪੱਸ਼ਟ ਪੰਜਾਬੀ ਵਿੱਚ ਖੇਤੀਬਾੜੀ ਸਲਾਹ ਦਿਓ।"
                    ]
                )
                st.success(res.text)
            except Exception as e:
                st.error(f"ਆਵਾਜ਼ ਪੜ੍ਹਨ ਵਿੱਚ ਐਰਰ: {e}")

    st.divider()
    text_q = st.text_input("ਜਾਂ ਇੱਥੇ ਟਾਈਪ ਕਰਕੇ ਪੁੱਛੋ:")
    if st.button("💬 ਸਵਾਲ ਭੇਜੋ") and text_q:
        try:
            st.info(ask_gemini_cached(f"ਤੁਸੀਂ ਪੰਜਾਬ ਖੇਤੀਬਾੜੀ ਸਲਾਹਕਾਰ ਹੋ। ਸਪੱਸ਼ਟ ਪੰਜਾਬੀ ਵਿੱਚ ਜਵਾਬ ਦਿਓ: {text_q}"))
        except Exception as e:
            st.error(f"ਐਰਰ: {e}")
