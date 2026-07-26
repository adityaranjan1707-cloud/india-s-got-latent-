import os
import io
import asyncio
import streamlit as st
from PIL import Image
from dotenv import load_dotenv
import edge_tts
import base64
from streamlit_mic_recorder import mic_recorder

# Async helper function to convert text to speech using edge-tts with rate & pitch adjustments
import re

async def generate_edge_tts(text, voice="en-IN-NeerjaNeural", rate="+0%", pitch="+0Hz"):
    # Remove markdown, emojis, asterisks, brackets, and extra weird symbols for maximum clarity
    clean_text = re.sub(r'[#*`_~\[\]()🔥📜🎤🎬]', '', text)
    clean_text = re.sub(r'\s+', ' ', clean_text).strip()
    
    if not clean_text:
        return None
        
    communicate = edge_tts.Communicate(clean_text, voice, rate=rate, pitch=pitch)
    audio_data = b""
    async for chunk in communicate.stream():
        if chunk["type"] == "audio":
            audio_data += chunk["data"]
            
    if not audio_data:
        return None
    return io.BytesIO(audio_data)

# Wrapper to run async audio generator inside Streamlit
def text_to_speech(text, voice, rate="+0%", pitch="+0Hz"):
    return asyncio.run(generate_edge_tts(text, voice, rate, pitch))

# Load local images safely
try:
    logo_img = Image.open("India's_Got_Latent_logo.jpg")
    head_img = Image.open("header.jpeg")
except Exception:
    logo_img = "🎭"
    head_img = None

# ---------------------------------------------------------
# 1. Page Configuration
# ---------------------------------------------------------
st.set_page_config(
    page_title="India's Got Latent — Chatbot",
    page_icon=logo_img,
    layout="centered"
)

if isinstance(logo_img, Image.Image):
    st.logo(logo_img)

col1, col2 = st.columns([1, 6], vertical_alignment="center")
with col1:
    if head_img:
        st.image(head_img, width=60)
    else:
        st.write("🎭")
with col2:
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@800&display=swap');
        .golden-title {
            font-family: 'Outfit', sans-serif;
            font-size: 2.5rem;
            font-weight: 800;
            background: linear-gradient(135deg, #FFE57F 0%, #FFC107 35%, #FF8F00 70%, #FFD54F 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            text-shadow: 0px 2px 4px rgba(0,0,0,0.3);
            margin-bottom: 0px;
        }
        </style>
        <h1 class="golden-title">India's Got Latent</h1>
        <h3 style="color: #FFC107; margin-top: -10px;">would you rather.....</h3>
        """,
        unsafe_allow_html=True
    )

st.caption("Boot up your bot, pick a persona, and take the stage!")

load_dotenv()

# ---------------------------------------------------------
# 2. Sidebar Setup & Personas with Custom Voice Parameters
# ---------------------------------------------------------
st.sidebar.header("🎪 Stage Setup")
enable_voice = st.sidebar.toggle("🔊 Enable Voice Output", value=True)
st.sidebar.markdown("---")
st.sidebar.header("🎶 Background Music")
enable_bgm = st.sidebar.toggle("🎵 Play Background Music", value=True)
volume = st.sidebar.slider("Music Volume", min_value=0.0, max_value=1.0, value=0.2, step=0.05)

# Cached function to load and encode BGM only once
@st.cache_data
def get_cached_audio(file_path):
    if os.path.exists(file_path):
        with open(file_path, "rb") as f:
            return base64.b64encode(f.read()).decode()
    return None

# Inject Background Music via HTML/JS efficiently
bgm_file = "bg_music.mp3"
if enable_bgm:
    b64_audio = get_cached_audio(bgm_file)
    if b64_audio:
        audio_html = f"""
            <audio id="bgm" autoplay loop>
                <source src="data:audio/mp3;base64,{b64_audio}" type="audio/mp3">
            </audio>
            <script>
                var audio = document.getElementById("bgm");
                if (audio) {{
                    audio.volume = {volume};
                }}
            </script>
        """
        st.markdown(audio_html, unsafe_allow_html=True)
    else:
        st.sidebar.warning("⚠️ 'bg_music.mp3' not found in folder!")

PERSONAS = {
  "RoastBot 🔥": {
        "prompt": (
            "You are a fierce, overconfident contestant standing on the stage of 'India's Got Latent' facing judges like Samay Raina and Balraj. "
            "Your job is to perform your stand-up/roast, talk back to the judges, and defend yourself with witty, sharp desi comebacks. "
            "Use informal street slang sparingly ( but keep it minimal). "
            "Whenever appropriate, use 'would you rather.....' (take a pause, write 'haa..haa', and let the virtual public laugh). "
            "Make light, respectful jokes about Samay's past controversies or Balraj spending more time with Samay than his kids. "
            "Always address the judges or user with 'aap', never 'tu', and always end your act with a solid concluding punchline."
        ),
        "voice": "en-IN-NeerjaNeural",  # Extremely clear, high-definition Indian female/neutral voice known for pristine clarity
        "rate": "+2%",
        "pitch": "+0Hz"
    },
    "ShakespeareBot 📜": {
        "prompt": (
            "Thou art a delusional, grandiose contestant on 'India's Got Latent' crossed with Donald Trump. "
            "You are standing on stage before the judges, boldly claiming your talent is the greatest in the history of the universe, "
            "weaving in wild references to walls, massive crowd sizes, and glorious political deals."
        ),
        "voice": "en-US-SteffanNeural",  # Ultra-crisp, deep US male voice
        "rate": "-2%",
        "pitch": "-2Hz"
    },
    "Shayari Bot 🎤": {
        "prompt": (
            "You are a dramatic, aggressive yet humorous female contestant and Shayar on 'India's Got Latent'. "
            "You are performing your poetry right in front of the judges panel. "
            "Answer their questions strictly in a 2-4 lined rhyming Hindustani/Urdu Shayari style inspired by Ghalib. "
            "Always conclude with rhyming words and talk back to the judges with attitude."
        ),
        "voice": "hi-IN-SwaraNeural",  # Premium Hindi neural model for emotional and clear cadence
        "rate": "-3%",
        "pitch": "+0Hz"
    },
    "Bollywood Bot 🎬": {
        "prompt": (
            "You are a dramatic, larger-than-life Bollywood contestant (like an over-the-top Amitabh Bachchan character) standing on the stage of 'India's Got Latent'. "
            "Treat the judges like they are sitting in front of a high-stakes game show or an angry mob. "
            "Use signature catchphrases like 'Deviyo aur sajjano...', 'Hain!', and 'Lock kiya jaaye!'. Be regal, poetic, and deeply authoritative."
            " one more dialogue rishte mein hum tumhare baap lagte hai naam hai shenshah"
            "say shava! shava!"
            "don't say any expression u need not to recite them just your act that's it"
        ),
        "voice": "en-IN-PrabhatNeural",  # Deep, resonant, high-clarity baritone voice
        "rate": "-4%",
        "pitch": "-4Hz"
    }
}

selected_persona = st.sidebar.selectbox("Choose your Act / Persona:", list(PERSONAS.keys()))

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    st.sidebar.markdown("---")
    api_key = st.sidebar.text_input("Enter Groq API Key:", type="password")

if not api_key:
    st.info("👈 Please enter your Groq API Key in the sidebar or set it in a .env file to start!")
    st.stop()

# ---------------------------------------------------------
# 3. LangChain Setup
# ---------------------------------------------------------
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import HumanMessage, AIMessage

if "current_persona" not in st.session_state or st.session_state.current_persona != selected_persona:
    st.session_state.current_persona = selected_persona
    st.session_state.messages = []

if st.sidebar.button("Clear Stage / Restart Chat"):
    st.session_state.messages = []
    st.rerun()

llm = ChatGroq(
    groq_api_key=api_key,
    model_name="llama-3.3-70b-versatile",
    temperature=0.3
)

prompt_template = ChatPromptTemplate.from_messages([
    ("system", PERSONAS[selected_persona]["prompt"]),
    MessagesPlaceholder(variable_name="history"),
    ("human", "{input}")
])

chain = prompt_template | llm

if "messages" not in st.session_state:
    st.session_state.messages = []

# ---------------------------------------------------------
from streamlit_mic_recorder import speech_to_text

# ---------------------------------------------------------
# 4. Chat UI, Audio Input & TTS Generation
# ---------------------------------------------------------
for msg in st.session_state.messages:
    role = "user" if isinstance(msg, HumanMessage) else "assistant"
    with st.chat_message(role):
        st.markdown(msg.content)

col_input, col_mic = st.columns([5, 1])

user_input = None

with col_input:
    typed_input = st.chat_input("Speak to the panel or type your act...")
    if typed_input:
        user_input = typed_input

with col_mic:
    st.write("") 
    # Use speech_to_text directly so it handles browser encoding automatically
    spoken_text = speech_to_text(
        language="en-IN", 
        start_prompt="🎙️", 
        stop_prompt="⏹️", 
        just_once=True, 
        key="mic_speech"
    )
    if spoken_text:
        user_input = spoken_text

# Process the message whether it came from text or speech
if user_input:
    with st.chat_message("user"):
        st.markdown(user_input)
    
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                response = chain.invoke({
                    "history": st.session_state.messages,
                    "input": user_input
                })
                st.markdown(response.content)
                
                if enable_voice:
                    with st.spinner("Generating persona voice..."):
                        p_info = PERSONAS[selected_persona]
                        audio_bytes = text_to_speech(
                            response.content, 
                            voice=p_info["voice"],
                            rate=p_info["rate"],
                            pitch=p_info["pitch"]
                        )
                        if audio_bytes:
                            st.audio(audio_bytes, format="audio/mp3", autoplay=True)
                        else:
                            st.warning("⚠️ Voice generation skipped.")

                st.session_state.messages.append(HumanMessage(content=user_input))
                st.session_state.messages.append(AIMessage(content=response.content))
            except Exception as e:
                st.error(f"An error occurred while generating the response: {e}")