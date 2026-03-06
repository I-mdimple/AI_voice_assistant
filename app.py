"""
NOVA Voice Assistant — Python Backend
Flask server with jokes, fun facts, time, weather stubs, TTS
"""

import random
import datetime
import json
import os
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import pyttsx3
import threading

# Serve nova.html from the same folder as app.py
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
app = Flask(__name__, static_folder=BASE_DIR, static_url_path="")
CORS(app)

# ─── TTS ENGINE (runs in background thread) ──────────────────────────────────
tts_engine = pyttsx3.init()
tts_engine.setProperty("rate", 175)
tts_engine.setProperty("volume", 1.0)

# Try to pick a female voice if available
voices = tts_engine.getProperty("voices")
for v in voices:
    if "female" in v.name.lower() or "zira" in v.name.lower() or "samantha" in v.name.lower():
        tts_engine.setProperty("voice", v.id)
        break

tts_lock = threading.Lock()

def speak(text: str):
    def _speak():
        with tts_lock:
            tts_engine.say(text)
            tts_engine.runAndWait()
    t = threading.Thread(target=_speak, daemon=True)
    t.start()


# ─── CONTENT BANKS ───────────────────────────────────────────────────────────

JOKES = [
    ("Why don't scientists trust atoms?", "Because they make up everything!"),
    ("Why did the scarecrow win an award?", "Because he was outstanding in his field!"),
    ("I told my wife she was drawing her eyebrows too high.", "She looked surprised."),
    ("Why don't eggs tell jokes?", "They'd crack each other up!"),
    ("What do you call a fake noodle?", "An impasta!"),
    ("Why did the bicycle fall over?", "Because it was two-tired!"),
    ("What do you call cheese that isn't yours?", "Nacho cheese!"),
    ("Why can't you give Elsa a balloon?", "Because she'll let it go!"),
    ("What do you call a sleeping dinosaur?", "A dino-snore!"),
    ("I'm reading a book about anti-gravity.", "It's impossible to put down!"),
    ("Why did the math book look so sad?", "Because it had too many problems!"),
    ("What do you call a bear with no teeth?", "A gummy bear!"),
    ("Why did the golfer bring extra pants?", "In case he got a hole in one!"),
    ("What do you call a fish without eyes?", "A fsh!"),
    ("Why don't skeletons fight each other?", "They don't have the guts!"),
]

FUN_FACTS = [
    "Honey never spoils. Archaeologists have found 3,000-year-old honey in Egyptian tombs that was still edible!",
    "A group of flamingos is called a 'flamboyance.' How fitting!",
    "Octopuses have three hearts, blue blood, and can taste with their arms!",
    "The shortest war in history lasted only 38 to 45 minutes — between Britain and Zanzibar in 1896.",
    "Bananas are slightly radioactive because they contain potassium-40.",
    "A day on Venus is longer than a year on Venus — it rotates so slowly!",
    "Cleopatra lived closer in time to the Moon landing than to the construction of the Great Pyramid.",
    "The inventor of the Pringles can was buried in one — as per his own request.",
    "Scotland's national animal is the unicorn.",
    "There are more possible iterations of a chess game than atoms in the observable universe.",
    "Wombats produce cube-shaped poop — the only animal known to do so.",
    "A bolt of lightning is five times hotter than the surface of the sun.",
    "Sea otters hold hands while sleeping so they don't drift apart.",
    "The dot over a lowercase 'i' or 'j' is called a tittle.",
    "Crows can recognize and remember human faces — and hold grudges!",
    "Sloths only poop once a week, and can lose up to a third of their body weight doing so.",
    "The word 'nerd' was first coined by Dr. Seuss in 1950.",
    "Penguins propose to their mates with a pebble.",
    "Humans share 60% of their DNA with bananas.",
    "A 'jiffy' is an actual unit of time: 1/100th of a second.",
]

GREETINGS = [
    "Hey there! I'm Nova, your personal assistant. Ask me for a joke or a fun fact!",
    "Nova here! I'm ready to make you smile. Try asking for a joke!",
    "Hi! I'm Nova. I know jokes, fun facts, the time, and more. What can I do for you?",
]

UNKNOWN_RESPONSES = [
    "Hmm, I'm not sure about that. Try asking for a joke or a fun fact!",
    "I didn't quite catch that. I'm best at jokes and fun facts — give one a try!",
    "That's a bit outside my expertise. But I've got amazing jokes if you want one!",
]


# ─── INTENT PROCESSING ───────────────────────────────────────────────────────

def process_command(text: str) -> dict:
    text_lower = text.lower().strip()

    # ── Hello / greeting ──
    if any(w in text_lower for w in ["hello", "hi", "hey", "howdy", "greetings", "sup", "what's up"]):
        msg = random.choice(GREETINGS)
        speak(msg)
        return {"type": "greeting", "text": msg, "emoji": "👋"}

    # ── Joke ──
    if any(w in text_lower for w in ["joke", "funny", "laugh", "humor", "make me laugh", "tell me something funny"]):
        setup, punchline = random.choice(JOKES)
        speak(setup)
        import time; time.sleep(0.2)
        speak(punchline)
        return {"type": "joke", "setup": setup, "punchline": punchline, "emoji": "😂"}

    # ── Fun fact ──
    if any(w in text_lower for w in ["fact", "interesting", "did you know", "teach me", "something cool", "wow me", "amazing"]):
        fact = random.choice(FUN_FACTS)
        speak(f"Here's a fun fact! {fact}")
        return {"type": "fact", "text": fact, "emoji": "🤯"}

    # ── Time ──
    if any(w in text_lower for w in ["time", "what time", "clock"]):
        now = datetime.datetime.now().strftime("%I:%M %p")
        msg = f"The current time is {now}."
        speak(msg)
        return {"type": "time", "text": msg, "emoji": "🕐"}

    # ── Date ──
    if any(w in text_lower for w in ["date", "today", "what day", "day is it"]):
        today = datetime.datetime.now().strftime("%A, %B %d, %Y")
        msg = f"Today is {today}."
        speak(msg)
        return {"type": "date", "text": msg, "emoji": "📅"}

    # ── Name ──
    if any(w in text_lower for w in ["your name", "who are you", "what are you", "introduce"]):
        msg = "I'm Nova, your AI voice assistant! I love telling jokes and sharing fun facts."
        speak(msg)
        return {"type": "identity", "text": msg, "emoji": "🤖"}

    # ── Thanks ──
    if any(w in text_lower for w in ["thank", "thanks", "awesome", "great", "nice", "cool", "love it"]):
        msg = random.choice(["You're welcome!", "Glad I could help!", "Anytime! Ask me for another joke anytime.", "Happy to be here!"])
        speak(msg)
        return {"type": "thanks", "text": msg, "emoji": "😊"}

    # ── Goodbye ──
    if any(w in text_lower for w in ["bye", "goodbye", "see you", "quit", "exit", "later"]):
        msg = "Goodbye! Come back whenever you need a laugh!"
        speak(msg)
        return {"type": "bye", "text": msg, "emoji": "👋"}

    # ── Another / more ──
    if any(w in text_lower for w in ["another", "more", "again", "one more"]):
        if random.random() > 0.5:
            setup, punchline = random.choice(JOKES)
            speak(setup); speak(punchline)
            return {"type": "joke", "setup": setup, "punchline": punchline, "emoji": "😂"}
        else:
            fact = random.choice(FUN_FACTS)
            speak(f"Here's another one! {fact}")
            return {"type": "fact", "text": fact, "emoji": "🤯"}

    # ── Fallback ──
    msg = random.choice(UNKNOWN_RESPONSES)
    speak(msg)
    return {"type": "unknown", "text": msg, "emoji": "🤔"}


# ─── ROUTES ──────────────────────────────────────────────────────────────────

@app.route("/command", methods=["POST"])
def command():
    data = request.get_json(force=True)
    text = data.get("text", "").strip()
    if not text:
        return jsonify({"error": "No text provided"}), 400
    result = process_command(text)
    return jsonify(result)


@app.route("/speak", methods=["POST"])
def speak_route():
    data = request.get_json(force=True)
    text = data.get("text", "")
    if text:
        speak(text)
    return jsonify({"ok": True})


@app.route("/")
def index():
    return send_from_directory(BASE_DIR, "nova.html")

@app.route("/favicon.ico")
def favicon():
    return "", 204   # no favicon, return empty 204

@app.route("/ping")
def ping():
    return jsonify({"status": "Nova online", "time": datetime.datetime.now().isoformat()})


# ─── MAIN ────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("\n🎙️  NOVA Voice Assistant Backend")
    print("="*40)
    print("Server starting at http://localhost:5000")
    print("Open nova.html in your browser to begin!\n")
    speak("Nova is online and ready!")
    app.run(host="0.0.0.0", port=5000, debug=False)
