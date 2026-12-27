import os
import io
import requests
import streamlit as st
from PIL import Image
from gtts import gTTS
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

def make_voice_audio(text, lang_code="pa"):
    clean_text = text.replace("*", "").replace("#", "").strip()
    tts = gTTS(text=clean_text, lang=lang_code, slow=False)
    audio_fp = io.BytesIO()
    tts.write_to_fp(audio_fp)
    audio_fp.seek(0)
    return audio_fp

@st.cache_data(ttl=600)
def fetch_live_weather(search_query):
    geo_url = "".join(["https://", "geocoding-api.", "open-meteo.com", "/v1/search"])
    geo_res = requests.get(geo_url, params={"name": search_query, "count": 10, "language": "en", "format": "json"}, timeout=5).json()
    if not geo_res.get("results"):
        return None
    results = geo_res["results"]
    in_results = [r for r in results if r.get("country_code") == "IN"]
    loc = in_results[0] if in_results else results[0]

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

st.set_page_config(page_title="ਭਾਰਤ ਖੇਤੀਬਾੜੀ ਤੇ ਮੌਸਮ AI (All India Agri AI)", page_icon="🌾", layout="wide")
st.title("🌾 ਭਾਰਤ ਖੇਤੀਬਾੜੀ, ਲਾਈਵ ਮੌਸਮ, ਮੰਡੀ ਭਾਅ ਅਤੇ AI ਫ਼ਸਲ ਡਾਕਟਰ")

# ਭਾਸ਼ਾ ਚੁਣਨ ਦਾ ਵਿਕਲਪ (ਪੂਰੇ ਭਾਰਤ ਲਈ)
lang_choice = st.radio("🗣️ ਆਪਣੀ ਭਾਸ਼ਾ ਚੁਣੋ (Select Language):", ["ਪੰਜਾਬੀ (Punjabi)", "हिन्दी (Hindi)"], horizontal=True)
is_punjabi = "ਪੰਜਾਬੀ" in lang_choice
voice_lang = "pa" if is_punjabi else "hi"
reply_lang_name = "ਪੰਜਾਬੀ (ਗੁਰਮੁਖੀ)" if is_punjabi else "हिन्दी (देवनागरी)"

INDIA_MAJOR_CITIES = [
    "Ludhiana, Punjab", "Amritsar, Punjab", "Bathinda, Punjab", "Patiala, Punjab", "Jalandhar, Punjab",
    "Karnal, Haryana", "Hisar, Haryana", "Sirsa, Haryana", "Ambala, Haryana", "Rohtak, Haryana",
    "Jaipur, Rajasthan", "Sri Ganganagar, Rajasthan", "Hanumangarh, Rajasthan", "Kota, Rajasthan", "Bikaner, Rajasthan",
    "Lucknow, Uttar Pradesh", "Meerut, Uttar Pradesh", "Agra, Uttar Pradesh", "Varanasi, Uttar Pradesh", "Kanpur, Uttar Pradesh",
    "Indore, Madhya Pradesh", "Bhopal, Madhya Pradesh", "Ujjain, Madhya Pradesh",
    "Nashik, Maharashtra", "Pune, Maharashtra", "Nagpur, Maharashtra",
    "Ahmedabad, Gujarat", "Rajkot, Gujarat", "Surat, Gujarat",
    "Patna, Bihar", "Dehradun, Uttarakhand", "Shimla, Himachal Pradesh"
]

tab1, tab2, tab3, tab4 = st.tabs([
    "🌦️ ਲਾਈਵ ਮੌਸਮ (All India)",
    "🌿 ਫ਼ਸਲ ਫੋਟੋ ਜਾਂਚ",
    "🏪 ਮੰਡੀ ਭਾਅ (All India Mandi)",
    "🎙️ ਬੋਲ ਕੇ ਪੁੱਛੋ ਤੇ ਸੁਣੋ (Voice AI)"
])

with tab1:
    st.subheader("🌦️ ਭਾਰਤ ਦੇ ਕਿਸੇ ਵੀ ਪਿੰਡ, ਸ਼ਹਿਰ ਜਾਂ ਪਿੰਨ ਕੋਡ ਦਾ ਲਾਈਵ ਮੌਸਮ")
    col_s1, col_s2 = st.columns([2, 1])
    typed_location = col_s1.text_input(
        "🔍 ਪਿੰਡ, ਸ਼ਹਿਰ ਜਾਂ 6-ਅੰਕਾਂ ਦਾ ਪਿੰਨ ਕੋਡ (Pin Code) ਲਿਖੋ:",
        placeholder="ਜਿਵੇਂ: Raikot, Hisar, Sri Ganganagar, Meerut, Indore, 141001..."
    )
    quick_city = col_s2.selectbox("ਜਾਂ ਭਾਰਤ ਦਾ ਪ੍ਰਮੁੱਖ ਸ਼ਹਿਰ ਚੁਣੋ:", ["-- ਕੋਈ ਨਹੀਂ --"] + INDIA_MAJOR_CITIES)

    if typed_location.strip():
        search_query = typed_location.strip()
    elif quick_city != "-- ਕੋਈ ਨਹੀਂ --":
        search_query = quick_city.split(",")[0].strip()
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
                prompt_img = f"ਤੁਸੀਂ ਭਾਰਤੀ ਖੇਤੀਬਾੜੀ ਵਿਗਿਆਨੀ ਹੋ। ਫੋਟੋ ਦੇਖ ਕੇ {reply_lang_name} ਭਾਸ਼ਾ ਵਿੱਚ ਫ਼ਸਲ, ਬਿਮਾਰੀ ਅਤੇ ਇਲਾਜ ਦੱਸੋ। {extra_note}"
                res = client.models.generate_content(model="gemini-3.5-flash-lite", contents=[img, prompt_img])
                st.info(res.text)
                st.audio(make_voice_audio(res.text, voice_lang), format="audio/mp3")
            except Exception as e:
                st.error(f"ਐਰਰ: {e}")

with tab3:
    st.subheader("🏪 ਪੂਰੇ ਭਾਰਤ ਦੀਆਂ ਮੰਡੀਆਂ ਦੇ ਭਾਅ ਅਤੇ AI ਜਾਣਕਾਰੀ")
    col1, col2 = st.columns(2)
    custom_mandi = col1.text_input("🔍 ਭਾਰਤ ਦੀ ਕਿਸੇ ਵੀ ਮੰਡੀ ਦਾ ਨਾਮ ਲਿਖੋ:", placeholder="ਜਿਵੇਂ: Khanna, Karnal, Azadpur Delhi, Neemuch, Nashik...")
    mandi_city = col1.selectbox("ਜਾਂ ਸੂਚੀ ਵਿੱਚੋਂ ਮੰਡੀ ਚੁਣੋ:", INDIA_MAJOR_CITIES)
    crop_name = col2.selectbox("ਫ਼ਸਲ ਚੁਣੋ:", [
        "ਕਣਕ (Wheat)", "ਝੋਨਾ / ਬਾਸਮਤੀ (Paddy/Basmati)", "ਸਰ੍ਹੋਂ (Mustard)",
        "ਨਰਮਾ / ਕਪਾਹ (Cotton)", "ਮੱਕੀ (Maize)", "ਆਲੂ (Potato)",
        "ਪਿਆਜ਼ (Onion)", "ਟਮਾਟਰ (Tomato)", "ਗੰਨਾ (Sugarcane)",
        "ਮੂੰਗੀ / ਦਾਲਾਂ (Pulses)", "ਸੋਇਆਬੀਨ (Soybean)", "ਬਾਜਰਾ / ਜਵਾਰ (Millet)"
    ])
    final_mandi = custom_mandi.strip() if custom_mandi.strip() else mandi_city

    if st.button("📊 ਮੰਡੀ ਭਾਅ ਅਤੇ ਸਲਾਹ ਦੇਖੋ"):
        try:
            m_prompt = f"ਤੁਸੀਂ ਭਾਰਤੀ ਖੇਤੀਬਾੜੀ ਮੰਡੀ ਵਿਸ਼ਲੇਸ਼ਕ ਹੋ। {final_mandi} ਮੰਡੀ ਵਿੱਚ {crop_name} ਦੇ ਮੌਜੂਦਾ MSP / ਅੰਦਾਜ਼ਨ ਮੰਡੀ ਭਾਅ (ਪ੍ਰਤੀ ਕੁਇੰਟਲ) ਅਤੇ ਮਾਰਕੀਟ ਰੁਝਾਨ ਬਾਰੇ {reply_lang_name} ਭਾਸ਼ਾ ਵਿੱਚ ਜਾਣਕਾਰੀ ਦਿਓ।"
            reply_m = ask_gemini_cached(m_prompt)
            st.info(reply_m)
            st.audio(make_voice_audio(reply_m, voice_lang), format="audio/mp3")
        except Exception as e:
            st.error(f"ਐਰਰ: {e}")

with tab4:
    st.subheader("🎙️ ਬੋਲ ਕੇ ਸਵਾਲ ਪੁੱਛੋ ਅਤੇ ਬੋਲ ਕੇ ਜਵਾਬ ਸੁਣੋ")
    audio_val = st.audio_input("🎤 ਮਾਈਕ ਦਬਾ ਕੇ ਆਪਣਾ ਸਵਾਲ ਬੋਲੋ:")
    if audio_val is not None:
        if st.button("🔊 ਸਵਾਲ ਭੇਜੋ ਅਤੇ ਆਵਾਜ਼ ਵਿੱਚ ਜਵਾਬ ਸੁਣੋ"):
            try:
                client = get_ai_client()
                audio_bytes = audio_val.read()
                voice_instruction = (
                    f"ਤੁਸੀਂ ਭਾਰਤੀ ਖੇਤੀਬਾੜੀ ਮਾਹਿਰ ਹੋ। ਇਸ ਆਡੀਓ ਵਿੱਚ ਕਿਸਾਨ ਨੇ {reply_lang_name} ਭਾਸ਼ਾ ਵਿੱਚ ਖੇਤੀਬਾੜੀ ਬਾਰੇ ਸਵਾਲ ਪੁੱਛਿਆ ਹੈ। "
                    f"ਪਹਿਲਾਂ ਆਡੀਓ ਦੇ ਪੰਜਾਬੀ/ਹਿੰਦੀ ਉਚਾਰਨ ਨੂੰ ਧਿਆਨ ਨਾਲ ਸਮਝੋ। "
                    f"ਜਵਾਬ ਵਿੱਚ ਕਿਸਾਨ ਦਾ ਸਵਾਲ ਬਿਲਕੁਲ ਨਾ ਲਿਖੋ ਅਤੇ ਨਾ ਦੁਹਰਾਓ। "
                    f"ਸਿੱਧਾ 3-4 ਛੋਟੇ, ਸਰਲ ਅਤੇ ਸਟੀਕ ਵਾਕਾਂ ਵਿੱਚ ਸਿਰਫ਼ {reply_lang_name} ਭਾਸ਼ਾ ਵਿੱਚ ਸਹੀ ਖੇਤੀਬਾੜੀ ਜਵਾਬ ਦਿਓ।"
                )
                with st.spinner("AI ਤੁਹਾਡੀ ਆਵਾਜ਼ ਧਿਆਨ ਨਾਲ ਸੁਣ ਰਿਹਾ ਹੈ..."):
                    res = client.models.generate_content(
                        model="gemini-3.5-flash-lite",
                        contents=[
                            types.Part.from_bytes(data=audio_bytes, mime_type="audio/wav"),
                            voice_instruction
                        ],
                        config=types.GenerateContentConfig(temperature=0.2)
                    )
                    st.success(res.text)
                    st.audio(make_voice_audio(res.text, voice_lang), format="audio/mp3", autoplay=True)
            except Exception as e:
                st.error(f"ਆਵਾਜ਼ ਪੜ੍ਹਨ ਵਿੱਚ ਐਰਰ: {e}")

    st.divider()
    text_q = st.text_input("ਜਾਂ ਇੱਥੇ ਟਾਈਪ ਕਰਕੇ ਪੁੱਛੋ:")
    if st.button("💬 ਟਾਈਪ ਕੀਤੇ ਸਵਾਲ ਦਾ ਜਵਾਬ ਲਓ") and text_q:
        try:
            reply_t = ask_gemini_cached(
                f"ਤੁਸੀਂ ਭਾਰਤੀ ਖੇਤੀਬਾੜੀ ਸਲਾਹਕਾਰ ਹੋ। ਸਵਾਲ ਦੁਹਰਾਏ ਬਿਨਾਂ ਸਿੱਧਾ ਸਪੱਸ਼ਟ {reply_lang_name} ਭਾਸ਼ਾ ਵਿੱਚ ਜਵਾਬ ਦਿਓ: {text_q}"
            )
            st.info(reply_t)
            st.audio(make_voice_audio(reply_t, voice_lang), format="audio/mp3", autoplay=True)
        except Exception as e:
            st.error(f"ਐਰਰ: {e}")


    st.divider()
    text_q = st.text_input("ਜਾਂ ਇੱਥੇ ਟਾਈਪ ਕਰਕੇ ਪੁੱਛੋ:")
    if st.button("💬 ਟਾਈਪ ਕੀਤੇ ਸਵਾਲ ਦਾ ਜਵਾਬ ਲਓ") and text_q:
        try:
            reply_t = ask_gemini_cached(
                f"ਤੁਸੀਂ ਭਾਰਤੀ ਖੇਤੀਬਾੜੀ ਸਲਾਹਕਾਰ ਹੋ। ਸਵਾਲ ਦੁਹਰਾਏ ਬਿਨਾਂ ਸਿੱਧਾ ਸਪੱਸ਼ਟ {reply_lang_name} ਭਾਸ਼ਾ ਵਿੱਚ ਜਵਾਬ ਦਿਓ: {text_q}"
            )
            st.info(reply_t)
            st.audio(make_voice_audio(reply_t, voice_lang), format="audio/mp3", autoplay=True)
        except Exception as e:
            st.error(f"ਐਰਰ: {e}")


    st.divider()
    text_q = st.text_input("ਜਾਂ ਇੱਥੇ ਟਾਈਪ ਕਰਕੇ ਪੁੱਛੋ:")
    if st.button("💬 ਟਾਈਪ ਕੀਤੇ ਸਵਾਲ ਦਾ ਜਵਾਬ ਲਓ") and text_q:
        try:
            reply_t = ask_gemini_cached(f"ਤੁਸੀਂ ਭਾਰਤੀ ਖੇਤੀਬਾੜੀ ਸਲਾਹਕਾਰ ਹੋ। ਸਪੱਸ਼ਟ {reply_lang_name} ਭਾਸ਼ਾ ਵਿੱਚ ਜਵਾਬ ਦਿਓ: {text_q}")
            st.info(reply_t)
            st.audio(make_voice_audio(reply_t, voice_lang), format="audio/mp3", autoplay=True)
        except Exception as e:
            st.error(f"ਐਰਰ: {e}")
