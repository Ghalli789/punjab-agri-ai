import os
import requests
import streamlit as st
from PIL import Image
from dotenv import load_dotenv
from google import genai

load_dotenv(override=True)

def get_secret(key_name):
    try:
        if key_name in st.secrets:
            return str(st.secrets[key_name]).strip()
    except Exception:
        pass
    return os.getenv(key_name, "").strip()

st.set_page_config(page_title="ਪੰਜਾਬ ਖੇਤੀਬਾੜੀ ਤੇ ਮੌਸਮ AI", page_icon="🌾", layout="wide")
st.title("🌾 ਪੰਜਾਬ ਖੇਤੀਬਾੜੀ, ਲਾਈਵ ਮੌਸਮ ਅਤੇ AI ਫ਼ਸਲ ਡਾਕਟਰ")

# 3 ਮੁੱਖ ਟੈਬਸ
tab1, tab2, tab3 = st.tabs(["🌦️ ਲਾਈਵ ਮੌਸਮ ਅਤੇ ਖੇਤੀ ਸਲਾਹ", "🌿 ਫੋਟੋ ਤੋਂ ਫ਼ਸਲ ਦੀ ਬਿਮਾਰੀ ਪਛਾਣੋ", "💬 ਪੰਜਾਬੀ ਖੇਤੀਬਾੜੀ AI ਸਹਾਇਕ"])

# --- ਟੈਬ 1: ਲਾਈਵ ਮੌਸਮ (Open-Meteo ਮੁਫ਼ਤ API) ---
with tab1:
    st.subheader("🌦️ ਆਪਣੇ ਸ਼ਹਿਰ ਜਾਂ ਇਲਾਕੇ ਦਾ ਲਾਈਵ ਮੌਸਮ ਦੇਖੋ")
    city_name = st.text_input("ਸ਼ਹਿਰ ਦਾ ਨਾਮ ਅੰਗਰੇਜ਼ੀ ਵਿੱਚ ਲਿਖੋ (ਜਿਵੇਂ Ludhiana, Amritsar, Patiala, Bathinda, Moga, Jalandhar):", value="Ludhiana")

    if st.button("🔍 ਮੌਸਮ ਅਤੇ ਖੇਤੀ ਰਿਪੋਰਟ ਦੇਖੋ") or city_name:
        try:
                        # 1. ਸ਼ਹਿਰ ਦੇ ਕੋਆਰਡੀਨੇਟਸ (Latitude/Longitude) ਲੱਭਣਾ
            geo_url = f"https://open-meteo.com{city_name}&count=1&language=en&format=json"
            geo_res = requests.get(geo_url).json()

            if geo_res.get("results"):
                loc = geo_res["results"][0]
                lat, lon = loc["latitude"], loc["longitude"]
                full_place = f"{loc['name']}, {loc.get('admin1', '')}, {loc.get('country', '')}"

                # 2. ਲਾਈਵ ਮੌਸਮ ਅਤੇ 5-ਦਿਨਾਂ ਦੀ ਭਵਿੱਖਬਾਣੀ ਲੈਣਾ
                weather_url = (
                    f"https://open-meteo.com{lat}&longitude={lon}"
                    "&current=temperature_2m,relative_humidity_2m,wind_speed_10m,precipitation"
                    "&daily=temperature_2m_max,temperature_2m_min,precipitation_probability_max"
                    "&timezone=auto&forecast_days=5"
                )

                )
                w_res = requests.get(weather_url).json()
                curr = w_res["current"]
                daily = w_res["daily"]

                st.success(f"📍 ਸਥਾਨ: **{full_place}**")
                c1, c2, c3, c4 = st.columns(4)
                c1.metric("🌡️ ਮੌਜੂਦਾ ਤਾਪਮਾਨ", f"{curr['temperature_2m']} °C")
                c2.metric("💧 ਹਵਾ ਵਿੱਚ ਨਮੀ", f"{curr['relative_humidity_2m']} %")
                c3.metric("💨 ਹਵਾ ਦੀ ਰਫ਼ਤਾਰ", f"{curr['wind_speed_10m']} km/h")
                c4.metric("🌧️ ਮੌਜੂਦਾ ਮੀਂਹ", f"{curr['precipitation']} mm")

                st.markdown("### 📅 ਅਗਲੇ 5 ਦਿਨਾਂ ਦੀ ਮੌਸਮ ਭਵਿੱਖਬਾਣੀ")
                forecast_list = []
                for i in range(len(daily["time"])):
                    forecast_list.append({
                        "ਤਾਰੀਖ਼": daily["time"][i],
                        "ਵੱਧ ਤੋਂ ਵੱਧ ਤਾਪਮਾਨ (°C)": daily["temperature_2m_max"][i],
                        "ਘੱਟ ਤੋਂ ਘੱਟ ਤਾਪਮਾਨ (°C)": daily["temperature_2m_min"][i],
                        "ਮੀਂਹ ਦੀ ਸੰਭਾਵਨਾ (%)": f"{daily['precipitation_probability_max'][i]}%"
                    })
                st.table(forecast_list)

                # 3. Gemini AI ਤੋਂ ਮੌਸਮ ਮੁਤਾਬਕ ਖੇਤੀ ਸਲਾਹ
                st.subheader("🤖 AI ਮੌਸਮ ਅਧਾਰਿਤ ਖੇਤੀਬਾੜੀ ਸਲਾਹ")
                api_key = get_secret("GEMINI_API_KEY")
                client = genai.Client(api_key=api_key)
                weather_summary = f"ਸਥਾਨ: {full_place}, ਤਾਪਮਾਨ: {curr['temperature_2m']}°C, ਨਮੀ: {curr['relative_humidity_2m']}%, ਹਵਾ: {curr['wind_speed_10m']} km/h, 5-ਦਿਨ ਭਵਿੱਖਬਾਣੀ: {forecast_list}"
                prompt = f"ਤੁਸੀਂ ਪੰਜਾਬ ਦੇ ਤਜਰਬੇਕਾਰ ਖੇਤੀਬਾੜੀ ਮਾਹਰ ਹੋ। ਹੇਠਾਂ ਦਿੱਤੇ ਮੌਸਮ ਦੇ ਅੰਕੜਿਆਂ ਮੁਤਾਬਕ ਪੰਜਾਬ ਦੇ ਕਿਸਾਨਾਂ ਨੂੰ ਆਮ ਪੰਜਾਬੀ ਵਿੱਚ ਦੱਸੋ ਕਿ ਇਸ ਵੇਲੇ ਸਿੰਚਾਈ (ਪਾਣੀ ਲਾਉਣ), ਸਪਰੇਅ ਕਰਨ, ਅਤੇ ਮੌਜੂਦਾ ਫ਼ਸਲਾਂ ਦੀ ਸੰਭਾਲ ਲਈ ਕੀ ਧਿਆਨ ਰੱਖਣਾ ਚਾਹੀਦਾ ਹੈ:\n{weather_summary}"
                
                with st.spinner("AI ਮੌਸਮ ਦੇ ਹਿਸਾਬ ਨਾਲ ਖੇਤੀ ਸਲਾਹ ਤਿਆਰ ਕਰ ਰਿਹਾ ਹੈ..."):
                    ai_reply = client.models.generate_content(model="gemini-3.5-flash-lite", contents=prompt)
                    st.info(ai_reply.text)
            else:
                st.error("❌ ਇਹ ਸ਼ਹਿਰ ਨਹੀਂ ਮਿਲਿਆ। ਕਿਰਪਾ ਕਰਕੇ ਸਹੀ ਸਪੈਲਿੰਗ ਲਿਖੋ (ਜਿਵੇਂ Sangrur, Barnala, Hoshiarpur)।")
        except Exception as e:
            st.error(f"ਮੌਸਮ ਡੇਟਾ ਲਿਆਉਣ ਵਿੱਚ ਸਮੱਸਿਆ ਆਈ: {e}")

# --- ਟੈਬ 2: ਫੋਟੋ ਤੋਂ ਫ਼ਸਲ ਦੀ ਬਿਮਾਰੀ ਪਛਾਣੋ (AI Crop Doctor) ---
with tab2:
    st.subheader("🌿 ਫ਼ਸਲ ਦੇ ਪੱਤੇ ਜਾਂ ਬੂਟੇ ਦੀ ਫੋਟੋ ਅਪਲੋਡ ਕਰੋ")
    st.write("ਕਿਸੇ ਵੀ ਫ਼ਸਲ (ਕਣਕ, ਝੋਨਾ, ਨਰਮਾ, ਸਬਜ਼ੀਆਂ) ਦੇ ਪੱਤੇ ਦੀ ਸਾਫ਼ ਫੋਟੋ ਖਿੱਚ ਕੇ ਅਪਲੋਡ ਕਰੋ—AI ਬਿਮਾਰੀ ਪਛਾਣ ਕੇ ਇਲਾਜ ਦੱਸੇਗਾ।")

    uploaded_img = st.file_uploader("ਫੋਟੋ ਚੁਣੋ (JPG, PNG):", type=["jpg", "jpeg", "png"])
    extra_note = st.text_input("ਜੇ ਕੁਝ ਹੋਰ ਦੱਸਣਾ ਚਾਹੋ (ਜਿਵੇਂ 'ਕਣਕ ਦੇ ਪੱਤੇ ਪੀਲੇ ਪੈ ਰਹੇ ਹਨ'):")

    if uploaded_img is not None:
        img = Image.open(uploaded_img)
        st.image(img, caption="ਅਪਲੋਡ ਕੀਤੀ ਗਈ ਫੋਟੋ", width=350)

        if st.button("🔬 AI ਨਾਲ ਫ਼ਸਲ ਦੀ ਜਾਂਚ ਕਰੋ"):
            try:
                api_key = get_secret("GEMINI_API_KEY")
                client = genai.Client(api_key=api_key)
                img_prompt = f"""
                ਤੁਸੀਂ ਇੱਕ ਖੇਤੀਬਾੜੀ ਵਿਗਿਆਨੀ (Plant Doctor) ਹੋ। ਇਸ ਫੋਟੋ ਨੂੰ ਧਿਆਨ ਨਾਲ ਦੇਖੋ ਅਤੇ ਪੰਜਾਬੀ ਵਿੱਚ ਦੱਸੋ:
                1. ਇਹ ਕਿਹੜੀ ਫ਼ਸਲ ਜਾਂ ਪੌਦਾ ਲੱਗ ਰਿਹਾ ਹੈ?
                2. ਇਸ ਉੱਤੇ ਕਿਹੜੀ ਬਿਮਾਰੀ, ਉੱਲੀ (Fungus), ਕੀੜਾ ਜਾਂ ਤੱਤਾਂ ਦੀ ਘਾਟ ਦਿਖਾਈ ਦੇ ਰਹੀ ਹੈ?
                3. ਇਸ ਦੀ ਰੋਕਥਾਮ ਅਤੇ ਇਲਾਜ ਲਈ ਕੀ ਉਪਾਅ (ਦੇਸੀ ਅਤੇ ਵਿਗਿਆਨਕ) ਕੀਤੇ ਜਾ ਸਕਦੇ ਹਨ?
                ਕਿਸਾਨ ਵੱਲੋਂ ਦਿੱਤੀ ਜਾਣਕਾਰੀ: {extra_note}
                """
                with st.spinner("AI ਫੋਟੋ ਦੀ ਜਾਂਚ ਕਰ ਰਿਹਾ ਹੈ..."):
                    res = client.models.generate_content(
                        model="gemini-3.5-flash-lite",
                        contents=[img, img_prompt]
                    )
                    st.success("📋 AI ਫ਼ਸਲ ਜਾਂਚ ਰਿਪੋਰਟ:")
                    st.write(res.text)
            except Exception as e:
                st.error(f"ਫੋਟੋ ਜਾਂਚ ਵਿੱਚ ਸਮੱਸਿਆ ਆਈ: {e}")

# --- ਟੈਬ 3: ਪੰਜਾਬੀ ਖੇਤੀਬਾੜੀ AI ਸਹਾਇਕ (Chat) ---
with tab3:
    st.subheader("💬 ਖੇਤੀਬਾੜੀ, ਖਾਦਾਂ, ਬੀਜਾਂ ਅਤੇ ਸਰਕਾਰੀ ਸਕੀਮਾਂ ਬਾਰੇ ਪੁੱਛੋ")
    if "agri_chat" not in st.session_state:
        st.session_state.agri_chat = []

    if st.button("🗑️ ਗੱਲਬਾਤ ਸਾਫ਼ ਕਰੋ"):
        st.session_state.agri_chat = []
        st.rerun()

    for m in st.session_state.agri_chat:
        with st.chat_message(m["role"]):
            st.write(m["content"])

    q = st.chat_input("ਆਪਣਾ ਖੇਤੀਬਾੜੀ ਸਵਾਲ ਪੰਜਾਬੀ ਵਿੱਚ ਲਿਖੋ...")
    if q:
        st.session_state.agri_chat.append({"role": "user", "content": q})
        with st.chat_message("user"):
            st.write(q)
        with st.chat_message("assistant"):
            try:
                api_key = get_secret("GEMINI_API_KEY")
                client = genai.Client(api_key=api_key)
                prompt = f"ਤੁਸੀਂ ਪੰਜਾਬ ਖੇਤੀਬਾੜੀ ਯੂਨੀਵਰਸਿਟੀ (PAU) ਦੇ ਪੱਧਰ ਦੇ ਖੇਤੀਬਾੜੀ ਸਲਾਹਕਾਰ ਹੋ। ਕਿਸਾਨ ਦੇ ਸਵਾਲ ਦਾ ਸਪੱਸ਼ਟ, ਸਰਲ ਅਤੇ ਵਿਹਾਰਕ ਪੰਜਾਬੀ ਵਿੱਚ ਜਵਾਬ ਦਿਓ:\nਸਵਾਲ: {q}"
                ans = client.models.generate_content(model="gemini-3.5-flash-lite", contents=prompt)
                st.write(ans.text)
                st.session_state.agri_chat.append({"role": "assistant", "content": ans.text})
            except Exception as e:
                st.error(f"ਸਮੱਸਿਆ ਆਈ: {e}")
