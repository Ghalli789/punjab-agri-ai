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

st.set_page_config(page_title="ਪੰਜਾਬ ਖੇਤੀਬਾੜੀ ਤੇ ਮੌਸਮ AI", page_icon="🌾", layout="wide")
st.title("🌾 ਪੰਜਾਬ ਖੇਤੀਬਾੜੀ, ਲਾਈਵ ਮੌਸਮ, ਮੰਡੀ ਭਾਅ ਅਤੇ AI ਡਾਕਟਰ")

# ਪੰਜਾਬ ਦੇ ਸਾਰੇ 23 ਜ਼ਿਲ੍ਹੇ ਅਤੇ ਪ੍ਰਮੁੱਖ ਸ਼ਹਿਰ/ਕਸਬੇ
PUNJAB_CITIES = {
    "ਲੁਧਿਆਣਾ (Ludhiana)": "Ludhiana",
    "ਅੰਮ੍ਰਿਤਸਰ (Amritsar)": "Amritsar",
    "ਜਲੰਧਰ (Jalandhar)": "Jalandhar",
    "ਪਟਿਆਲਾ (Patiala)": "Patiala",
    "ਬਠਿੰਡਾ (Bathinda)": "Bathinda",
    "ਮੋਗਾ (Moga)": "Moga",
    "ਸੰਗਰੂਰ (Sangrur)": "Sangrur",
    "ਬਰਨਾਲਾ (Barnala)": "Barnala",
    "ਮਾਨਸਾ (Mansa)": "Mansa",
    "ਫ਼ਿਰੋਜ਼ਪੁਰ (Firozpur)": "Firozpur",
    "ਫ਼ਾਜ਼ਿਲਕਾ (Fazilka)": "Fazilka",
    "ਸ੍ਰੀ ਮੁਕਤਸਰ ਸਾਹਿਬ (Muktsar)": "Muktsar",
    "ਫ਼ਰੀਦਕੋਟ (Faridkot)": "Faridkot",
    "ਤਰਨ ਤਾਰਨ (Tarn Taran)": "Tarn Taran",
    "ਗੁਰਦਾਸਪੁਰ (Gurdaspur)": "Gurdaspur",
    "ਪਠਾਨਕੋਟ (Pathankot)": "Pathankot",
    "ਹੁਸ਼ਿਆਰਪੁਰ (Hoshiarpur)": "Hoshiarpur",
    "ਕਪੂਰਥਲਾ (Kapurthala)": "Kapurthala",
    "ਸ਼ਹੀਦ ਭਗਤ ਸਿੰਘ ਨਗਰ / ਨਵਾਂਸ਼ਹਿਰ (Nawanshahr)": "Nawanshahr",
    "ਰੂਪਨਗਰ / ਰੋਪੜ (Rupnagar)": "Rupnagar",
    "ਐੱਸ.ਏ.ਐੱਸ. ਨਗਰ / ਮੋਹਾਲੀ (Mohali)": "Mohali",
    "ਫ਼ਤਿਹਗੜ੍ਹ ਸਾਹਿਬ (Fatehgarh Sahib)": "Fatehgarh Sahib",
    "ਮਲੇਰਕੋਟਲਾ (Malerkotla)": "Malerkotla",
    "ਖੰਨਾ (Khanna)": "Khanna",
    "ਜਗਰਾਉਂ (Jagraon)": "Jagraon",
    "ਅਬੋਹਰ (Abohar)": "Abohar",
    "ਬਟਾਲਾ (Batala)": "Batala",
    "ਫਗਵਾੜਾ (Phagwara)": "Phagwara",
    "ਰਾਜਪੁਰਾ (Rajpura)": "Rajpura",
    "ਸੁਨਾਮ (Sunam)": "Sunam",
    "ਨਾਭਾ (Nabha)": "Nabha",
    "ਕੋਟਕਪੂਰਾ (Kotkapura)": "Kotkapura",
    "ਜ਼ੀਰਾ (Zira)": "Zira",
    "ਨਕੋਦਰ (Nakodar)": "Nakodar",
    "ਹੋਰ ਸ਼ਹਿਰ ਜਾਂ ਪਿੰਡ ਖੁਦ ਲਿਖੋ (Custom)": "CUSTOM"
}

tab1, tab2, tab3, tab4 = st.tabs([
    "🌦️ ਲਾਈਵ ਮੌਸਮ",
    "🌿 ਫ਼ਸਲ ਫੋਟੋ ਜਾਂਚ",
    "🏪 ਮੰਡੀ ਭਾਅ (Mandi Rates)",
    "🎙️ ਬੋਲ ਕੇ ਪੁੱਛੋ (Voice AI)"
])

with tab1:
    st.subheader("🌦️ ਪੰਜਾਬ ਦੇ ਕਿਸੇ ਵੀ ਸ਼ਹਿਰ ਜਾਂ ਪਿੰਡ ਦਾ ਲਾਈਵ ਮੌਸਮ")
    col_w1, col_w2 = st.columns(2)
    selected_punjab_city = col_w1.selectbox("ਪੰਜਾਬ ਦਾ ਸ਼ਹਿਰ/ਜ਼ਿਲ੍ਹਾ ਚੁਣੋ:", list(PUNJAB_CITIES.keys()))
    
    if PUNJAB_CITIES[selected_punjab_city] == "CUSTOM":
        city_query = col_w2.text_input("ਆਪਣੇ ਪਿੰਡ ਜਾਂ ਸ਼ਹਿਰ ਦਾ ਨਾਮ ਅੰਗਰੇਜ਼ੀ ਵਿੱਚ ਲਿਖੋ (ਜਿਵੇਂ Raikot, Samrala, Dhuri):", value="Raikot")
    else:
        city_query = PUNJAB_CITIES[selected_punjab_city]
        col_w2.info(f"ਚੁਣਿਆ ਹੋਇਆ ਸਥਾਨ: **{selected_punjab_city}**")

    if st.button("🔍 ਲਾਈਵ ਮੌਸਮ ਦੇਖੋ") or city_query:
        try:
            geo_url = "".join(["https://", "geocoding-api.", "open-meteo.com", "/v1/search"])
            geo_params = {"name": city_query.strip(), "count": 5, "language": "en", "format": "json"}
            geo_res = requests.get(geo_url, params=geo_params, timeout=10).json()

            if geo_res.get("results"):
                # ਭਾਰਤ/ਪੰਜਾਬ ਵਾਲੇ ਨਤੀਜੇ ਨੂੰ ਤਰਜੀਹ ਦੇਣਾ
                results = geo_res["results"]
                loc = next((r for r in results if r.get("country_code") == "IN"), results[0])
                lat, lon = loc["latitude"], loc["longitude"]
                full_place = f"{loc['name']}, {loc.get('admin1', '')}, {loc.get('country', '')}"

                w_url = "".join(["https://", "api.", "open-meteo.com", "/v1/forecast"])
                w_params = {
                    "latitude": lat,
                    "longitude": lon,
                    "current": "temperature_2m,relative_humidity_2m,wind_speed_10m,precipitation",
                    "daily": "temperature_2m_max,temperature_2m_min,precipitation_probability_max",
                    "timezone": "auto",
                    "forecast_days": 5
                }
                w_res = requests.get(w_url, params=w_params, timeout=10).json()
                curr, daily = w_res["current"], w_res["daily"]

                st.success(f"📍 ਲਾਈਵ ਮੌਸਮ ਸਥਾਨ: **{full_place}**")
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
                st.error("❌ ਇਹ ਪਿੰਡ ਜਾਂ ਸ਼ਹਿਰ ਨਹੀਂ ਮਿਲਿਆ। ਕਿਰਪਾ ਕਰਕੇ ਨੇੜਲੇ ਵੱਡੇ ਕਸਬੇ ਜਾਂ ਸ਼ਹਿਰ ਦਾ ਨਾਮ ਅੰਗਰੇਜ਼ੀ ਵਿੱਚ ਲਿਖੋ।")
        except Exception as e:
            st.error(f"ਮੌਸਮ ਲਿਆਉਣ ਵਿੱਚ ਐਰਰ: {e}")

with tab2:
    st.subheader("🌿 ਫ਼ਸਲ ਦੇ ਪੱਤੇ ਦੀ ਫੋਟੋ ਤੋਂ ਬਿਮਾਰੀ ਪਛਾਣੋ")
    uploaded_img = st.file_uploader("ਫੋਟੋ ਅਪਲੋਡ ਕਰੋ:", type=["jpg", "jpeg", "png"])
    extra_note = st.text_input("ਹੋਰ ਵੇਰਵਾ (ਵਿਕਲਪਿਕ):")
    if uploaded_img is not None:
        img = Image.open(uploaded_img)
        st.image(img, width=300)
        if st.button("🔬 ਜਾਂਚ ਕਰੋ"):
            try:
                client = genai.Client(api_key=get_secret("GEMINI_API_KEY"))
                prompt_img = f"ਤੁਸੀਂ ਖੇਤੀਬਾੜੀ ਵਿਗਿਆਨੀ ਹੋ। ਫੋਟੋ ਦੇਖ ਕੇ ਪੰਜਾਬੀ ਵਿੱਚ ਫ਼ਸਲ, ਬਿਮਾਰੀ ਅਤੇ ਇਲਾਜ ਦੱਸੋ। {extra_note}"
                res = client.models.generate_content(model="gemini-3.5-flash-lite", contents=[img, prompt_img])
                st.info(res.text)
            except Exception as e:
                st.error(f"ਐਰਰ: {e}")

with tab3:
    st.subheader("🏪 ਪੰਜਾਬ ਦੀਆਂ ਸਾਰੀਆਂ ਮੰਡੀਆਂ ਦੇ ਭਾਅ ਅਤੇ AI ਜਾਣਕਾਰੀ")
    col1, col2 = st.columns(2)
    mandi_list = [k for k in PUNJAB_CITIES.keys() if PUNJAB_CITIES[k] != "CUSTOM"]
    mandi_city = col1.selectbox("ਪੰਜਾਬ ਦੀ ਮੰਡੀ ਚੁਣੋ:", mandi_list)
    crop_name = col2.selectbox("ਫ਼ਸਲ ਚੁਣੋ:", [
        "ਕਣਕ (Wheat)", "ਝੋਨਾ / ਬਾਸਮਤੀ (Paddy/Basmati)", "ਸਰ੍ਹੋਂ (Mustard)",
        "ਨਰਮਾ / ਕਪਾਹ (Cotton)", "ਮੱਕੀ (Maize)", "ਆਲੂ (Potato)",
        "ਪਿਆਜ਼ (Onion)", "ਟਮਾਟਰ (Tomato)", "ਗੋਭੀ (Cauliflower)",
        "ਮਟਰ (Peas)", "ਗੰਨਾ (Sugarcane)", "ਮੂੰਗੀ / ਦਾਲਾਂ (Moong/Pulses)"
    ])
    if st.button("📊 ਮੰਡੀ ਭਾਅ ਅਤੇ ਸਲਾਹ ਦੇਖੋ"):
        try:
            client = genai.Client(api_key=get_secret("GEMINI_API_KEY"))
            m_prompt = f"ਤੁਸੀਂ ਪੰਜਾਬ ਖੇਤੀਬਾੜੀ ਮੰਡੀ ਵਿਸ਼ਲੇਸ਼ਕ ਹੋ। {mandi_city} ਮੰਡੀ ਵਿੱਚ {crop_name} ਦੇ ਮੌਜੂਦਾ MSP / ਅੰਦਾਜ਼ਨ ਮੰਡੀ ਭਾਅ (ਪ੍ਰਤੀ ਕੁਇੰਟਲ), ਮਾਰਕੀਟ ਰੁਝਾਨ, ਅਤੇ ਫ਼ਸਲ ਵੇਚਣ/ਸੰਭਾਲਣ ਬਾਰੇ ਆਮ ਪੰਜਾਬੀ ਵਿੱਚ ਜਾਣਕਾਰੀ ਦਿਓ।"
            with st.spinner("ਜਾਣਕਾਰੀ ਲਿਆਈ ਜਾ ਰਹੀ ਹੈ..."):
                m_res = client.models.generate_content(model="gemini-3.5-flash-lite", contents=m_prompt)
                st.info(m_res.text)
        except Exception as e:
            st.error(f"ਐਰਰ: {e}")

with tab4:
    st.subheader("🎙️ ਪੰਜਾਬੀ ਵਿੱਚ ਬੋਲ ਕੇ ਜਾਂ ਲਿਖ ਕੇ ਸਵਾਲ ਪੁੱਛੋ")
    audio_val = st.audio_input("🎤 ਮਾਈਕ ਦਬਾ ਕੇ ਆਪਣਾ ਸਵਾਲ ਪੰਜਾਬੀ ਵਿੱਚ ਬੋਲੋ:")
    if audio_val is not None:
        if st.button("🔊 ਆਵਾਜ਼ ਦਾ ਜਵਾਬ ਲਓ"):
            try:
                client = genai.Client(api_key=get_secret("GEMINI_API_KEY"))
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
            client = genai.Client(api_key=get_secret("GEMINI_API_KEY"))
            ans = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=f"ਤੁਸੀਂ ਪੰਜਾਬ ਖੇਤੀਬਾੜੀ ਸਲਾਹਕਾਰ ਹੋ। ਸਪੱਸ਼ਟ ਪੰਜਾਬੀ ਵਿੱਚ ਜਵਾਬ ਦਿਓ: {text_q}"
            )
            st.info(ans.text)
        except Exception as e:
            st.error(f"ਐਰਰ: {e}")
