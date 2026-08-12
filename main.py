from flask import Flask, request, jsonify, render_template, send_file
import os, requests
from groq import Groq
from elevenlabs import ElevenLabs
from gtts import gTTS   # FREE TTS

app = Flask(__name__)

# --------------------------------------
# API KEYS
# --------------------------------------
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
ELEVEN_API_KEY = os.getenv("ELEVEN_API_KEY")
DEEPGRAM_API_KEY = os.getenv("DEEPGRAM_API_KEY")

groq_client = Groq(api_key=GROQ_API_KEY)
tts_client = ElevenLabs(api_key=ELEVEN_API_KEY)

USER_NAME = "Vibha"
ASSISTANT_NAME = "Jarvis"


# ======================================================
# DEEPGRAM REAL SPEECH-TO-TEXT
# ======================================================
def deepgram_stt():
    url = "https://api.deepgram.com/v1/listen"

    with open("voice.webm", "rb") as f:
        audio_bytes = f.read()

    headers = {
        "Authorization": f"Token {DEEPGRAM_API_KEY}",
        "Content-Type": "audio/webm"
    }

    params = {"detect_language": "true", "punctuate": "true"}

    res = requests.post(url, headers=headers, params=params, data=audio_bytes)
    res_json = res.json()

    try:
        return res_json["results"]["channels"][0]["alternatives"][0]["transcript"].strip()
    except:
        print("Deepgram error:", res_json)
        return ""


# ======================================================
# LANGUAGE DETECTION
# ======================================================
def detect_language(text):
    t = text.lower()

    if any(w in t for w in ["उघड", "उघडा", "सुरू", "चालू"]):
        return "mr"
    if any(w in t for w in ["खोल", "खोलो", "चलाओ"]):
        return "hi"
    if any(w in t for w in ["ತೆರೆ", "ತೆರೆಯಿರಿ", "ತೆರೆಸಿ"]):
        return "kn"

    return "en"


# ======================================================
# COMMAND DETECTION
# ======================================================
def detect_command(text):
    t = text.lower()

    if "youtube" in t or "यूट्यूब" in t or "ಯೂಟ್ಯೂಬ್" in t:
        return "open_youtube"
    if "whatsapp" in t or "व्हाट्सअप" in t:
        return "open_whatsapp"
    if "instagram" in t or "इंस्टाग्राम" in t:
        return "open_instagram"
    if "google" in t or "गूगल" in t:
        return "open_google"
    if "chatgpt" in t or "चैटजीपीटी" in t:
        return "open_chatgpt"
    if "spotify" in t or "स्पॉटिफाय" in t:
        return "open_spotify"

    return None


# ======================================================
# COMMAND REPLY
# ======================================================
def command_reply(command, lang):
    replies = {
        "open_youtube": {
            "mr": "यूट्यूब उघडत आहे.",
            "hi": "यूट्यूब खोल रहा हूँ.",
            "kn": "ಯೂಟ್ಯೂಬ್ ತೆರೆಯಲಾಗುತ್ತಿದೆ.",
            "en": "Opening YouTube..."
        },
        "open_whatsapp": {
            "mr": "व्हॉट्सअॅप उघडत आहे.",
            "hi": "व्हाट्सऐप खोल रहा हूँ.",
            "kn": "ವಾಟ್ಸಾಪ್ ತೆರೆಯಲಾಗುತ್ತಿದೆ.",
            "en": "Opening WhatsApp..."
        },
        "open_instagram": {
            "mr": "इंस्टाग्राम उघडत आहे.",
            "hi": "इंस्टाग्राम खोल रहा हूँ.",
            "kn": "ಇನ್ಸ್ಟಾಗ್ರಾಂ ತೆರೆಯಲಾಗುತ್ತಿದೆ.",
            "en": "Opening Instagram..."
        },
        "open_google": {
            "mr": "गूगल उघडत आहे.",
            "hi": "गूगल खोल रहा हूँ.",
            "kn": "ಗೂಗಲ್ ತೆರೆಯಲಾಗುತ್ತಿದೆ.",
            "en": "Opening Google..."
        },
        "open_chatgpt": {
            "mr": "चैटजीपीटी उघडत आहे.",
            "hi": "चैटजीपीटी खोल रहा हूँ.",
            "kn": "ಚಾಟ್‌ಜಿಪಿಟಿ ತೆರೆಯಲಾಗುತ್ತಿದೆ.",
            "en": "Opening ChatGPT..."
        },
        "open_spotify": {
            "mr": "स्पॉटिफाय उघडत आहे.",
            "hi": "स्पॉटिफाय खोल रहा हूँ.",
            "kn": "ಸ್ಪಾಟಿಫೈ ತೆರೆಯಲಾಗುತ್ತಿದೆ.",
            "en": "Opening Spotify..."
        }
    }

    return replies.get(command, {}).get(lang, "Okay.")


# ======================================================
# HYBRID TTS (EN + HI = ElevenLabs)
# ======================================================
def generate_tts(text, lang):
    # -----------------------------------------
    # ⭐ Use ElevenLabs ONLY for English + Hindi
    # -----------------------------------------
    if lang in ["en", "hi"]:
        try:
            audio_stream = tts_client.text_to_speech.convert(
                voice_id="EXAVITQu4vr4xnSDxMaL",
                model_id="eleven_multilingual_v2",
                text=text
            )

            with open("response.mp3", "wb") as f:
                for chunk in audio_stream:
                    f.write(chunk)

            return "response.mp3"

        except Exception as e:
            print("ElevenLabs error, falling back:", e)

    # -----------------------------------------
    # ⭐ Marathi + Kannada ALWAYS USE FREE TTS
    # -----------------------------------------
    tts = gTTS(text=text, lang=lang if lang in ["mr", "kn", "hi", "en"] else "en")
    tts.save("response.mp3")
    return "response.mp3"


# ======================================================
# ROUTES
# ======================================================
@app.route("/")
def home():
    greeting = f"Hello {USER_NAME}, {ASSISTANT_NAME} is online. How can I help you today?"
    generate_tts(greeting, "en")
    return render_template("index.html")


# ------------------------------------------------------
# TEXT INPUT
# ------------------------------------------------------
@app.route("/voiceText", methods=["POST"])
def voice_text():
    text = request.json.get("text", "")
    lang = detect_language(text)
    command = detect_command(text)

    # Handle commands
    if command:
        reply = command_reply(command, lang)

        if command == "open_youtube": os.system("start https://youtube.com")
        if command == "open_whatsapp": os.system("start https://web.whatsapp.com")
        if command == "open_instagram": os.system("start https://instagram.com")
        if command == "open_google": os.system("start https://google.com")
        if command == "open_chatgpt": os.system("start https://chat.openai.com")
        if command == "open_spotify": os.system("start https://open.spotify.com")

        generate_tts(reply, lang)
        return jsonify({"message": reply})

    # -----------------------------------------
    # ⭐ Prevent repeated answers
    # -----------------------------------------
    ai = groq_client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {
                "role": "system",
                "content": f"You are {ASSISTANT_NAME}. Never repeat previous answers. "
                           f"Always reply freshly. Talk friendly with {USER_NAME}."
            },
            {"role": "user", "content": text}
        ]
    )

    reply = ai.choices[0].message.content
    generate_tts(reply, "en")

    return jsonify({"message": reply})


# ------------------------------------------------------
# VOICE INPUT
# ------------------------------------------------------
@app.route("/voice", methods=["POST"])
def voice():
    with open("voice.webm", "wb") as f:
        f.write(request.data)

    text = deepgram_stt()
    lang = detect_language(text)
    command = detect_command(text)

    if command:
        reply = command_reply(command, lang)

        if command == "open_youtube": os.system("start https://youtube.com")
        if command == "open_whatsapp": os.system("start https://web.whatsapp.com")
        if command == "open_instagram": os.system("start https://instagram.com")
        if command == "open_google": os.system("start https://google.com")
        if command == "open_chatgpt": os.system("start https://chat.openai.com")
        if command == "open_spotify": os.system("start https://open.spotify.com")

        generate_tts(reply, lang)
        return jsonify({"message": reply})

    # -----------------------------------------
    # GROQ fresh response
    # -----------------------------------------
    ai = groq_client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {
                "role": "system",
                "content": f"You are {ASSISTANT_NAME}. Do NOT repeat old answers. "
                           f"Reply fast and friendly to {USER_NAME}."
            },
            {"role": "user", "content": text}
        ]
    )

    reply = ai.choices[0].message.content
    generate_tts(reply, "en")

    return jsonify({"message": reply})


@app.route("/audio")
def audio_file():
    return send_file("response.mp3", mimetype="audio/mpeg")


if __name__ == "__main__":
    app.run(debug=True)
