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
    st.subheader("🌦️ ਕਿਸੇ ਵੀ ਪਿੰਡ, ਸ਼ਹਿਰ ਜਾਂ ਪਿੰਨ ਕੋਡ ਦਾ ਸਿੱਧਾ ਲਾਈਵ ਮੌਸਮ")
    
    col_s1, col_s2 = st.columns([2, 1])
    with col_s1:
        typed_location = st.text_input(
            "🔍 ਇੱਥੇ ਕਿਸੇ ਵੀ ਪਿੰਡ, ਸ਼ਹਿਰ ਜਾਂ ਪਿੰਨ ਕੋਡ (Pin Code) ਦਾ ਨਾਮ ਲਿਖੋ:",
            placeholder="ਜਿਵੇਂ: Raikot, Jagraon, Samrala, Dhuri, 141001..."
        )
    with col_s2:
        quick_district = st.selectbox(
            "ਜਾਂ ਜ਼ਿਲ੍ਹਾ ਚੁਣੋ (ਜੇ ਉੱਪਰ ਖਾਲੀ ਹੈ):",
            ["-- ਕੋਈ ਨਹੀਂ --"] + PUNJAB_DISTRICTS
        )

    # ਜੇ ਯੂਜ਼ਰ ਨੇ ਖੁਦ ਟਾਈਪ ਕੀਤਾ ਹੈ ਤਾਂ ਉਸ ਨੂੰ ਪਹਿਲ ਦਿਓ, ਨਹੀਂ ਤਾਂ ਚੁਣੇ ਹੋਏ ਜ਼ਿਲ੍ਹੇ ਨੂੰ ਲਓ
    if typed_location.strip():
        search_query = typed_location.strip()
    elif quick_district != "-- ਕੋਈ ਨਹੀਂ --":
        search_query = quick_district.split(" (")[0].strip()
    else:
        search_query = "Ludhiana"

    try:
        geo_url = "".join(["https://", "geocoding-api.", "open-meteo.com", "/v1/search"])
        geo_params = {"name": search_query, "count": 10, "language": "en", "format": "json"}
        geo_res = requests.get(geo_url, params=geo_params, timeout=10).json()

        if geo_res.get("results"):
            results = geo_res["results"]
            # ਜੇ ਇੱਕ ਤੋਂ ਵੱਧ ਪਿੰਡ/ਸ਼ਹਿਰ ਮਿਲਣ ਤਾਂ ਯੂਜ਼ਰ ਨੂੰ ਸਹੀ ਚੁਣਨ ਦੀ ਸਹੂਲਤ ਦਿਓ
            place_options = {}
            for r in results:
                label = f"{r['name']} — {r.get('admin2', '')}, {r.get('admin1', '')} ({r.get('country', '')})"
                place_options[label] = r

            if len(place_options) > 1:
                selected_label = st.selectbox("📍 ਮਿਲਦੇ-ਜੁਲਦੇ ਸਥਾਨਾਂ ਵਿੱਚੋਂ ਆਪਣਾ ਸਹੀ ਪਿੰਡ/ਸ਼ਹਿਰ ਚੁਣੋ:", list(place_options.keys()))
                loc = place_options[selected_label]
            else:
                loc = results[0]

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

            st.success(f"🌐 ਲਾਈਵ ਇੰਟਰਨੈੱਟ ਮੌਸਮ: **{full_place}**")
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
            st.warning(f"⚠️ '{search_query}' ਨਾਮ ਦਾ ਸਥਾਨ ਨਹੀਂ ਮਿਲਿਆ। ਕਿਰਪਾ ਕਰਕੇ ਸਹੀ ਅੰਗਰੇਜ਼ੀ ਸਪੈਲਿੰਗ ਜਾਂ ਪਿੰਨ ਕੋਡ (Pin Code) ਲਿਖ ਕੇ ਦੇਖੋ।")
    except Exception as e:
        st.error(f"ਇੰਟਰਨੈੱਟ ਤੋਂ ਮੌਸਮ ਲਿਆਉਣ ਵਿੱਚ ਐਰਰ: {e}")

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
    custom_mandi = col1.text_input("🔍 ਆਪਣੀ ਮੰਡੀ ਦਾ ਨਾਮ ਖੁਦ ਲਿਖੋ (ਜਿਵੇਂ Khanna, Jagraon, Doraha):", placeholder="ਖਾਲੀ ਛੱਡਣ 'ਤੇ ਹੇਠਾਂ ਚੁਣੀ ਮੰਡੀ ਵਰਤੀ ਜਾਵੇਗੀ")
    mandi_city = col1.selectbox("ਜਾਂ ਸੂਚੀ ਵਿੱਚੋਂ ਮੰਡੀ ਚੁਣੋ:", PUNJAB_DISTRICTS)
    
    crop_name = col2.selectbox("ਫ਼ਸਲ ਚੁਣੋ:", [
        "ਕਣਕ (Wheat)", "ਝੋਨਾ / ਬਾਸਮਤੀ (Paddy/Basmati)", "ਸਰ੍ਹੋਂ (Mustard)",
        "ਨਰਮਾ / ਕਪਾਹ (Cotton)", "ਮੱਕੀ (Maize)", "ਆਲੂ (Potato)",
        "ਪਿਆਜ਼ (Onion)", "ਟਮਾਟਰ (Tomato)", "ਗੋਭੀ (Cauliflower)",
        "ਮਟਰ (Peas)", "ਗੰਨਾ (Sugarcane)", "ਮੂੰਗੀ / ਦਾਲਾਂ (Moong/Pulses)"
    ])
    final_mandi = custom_mandi.strip() if custom_mandi.strip() else mandi_city

    if st.button("📊 ਮੰਡੀ ਭਾਅ ਅਤੇ ਸਲਾਹ ਦੇਖੋ"):
        try:
            client = genai.Client(api_key=get_secret("GEMINI_API_KEY"))
            m_prompt = f"ਤੁਸੀਂ ਪੰਜਾਬ ਖੇਤੀਬਾੜੀ ਮੰਡੀ ਵਿਸ਼ਲੇਸ਼ਕ ਹੋ। {final_mandi} ਮੰਡੀ ਵਿੱਚ {crop_name} ਦੇ ਮੌਜੂਦਾ MSP / ਅੰਦਾਜ਼ਨ ਮੰਡੀ ਭਾਅ (ਪ੍ਰਤੀ ਕੁਇੰਟਲ), ਮਾਰਕੀਟ ਰੁਝਾਨ, ਅਤੇ ਫ਼ਸਲ ਵੇਚਣ/ਸੰਭਾਲਣ ਬਾਰੇ ਆਮ ਪੰਜਾਬੀ ਵਿੱਚ ਜਾਣਕਾਰੀ ਦਿਓ।"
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
