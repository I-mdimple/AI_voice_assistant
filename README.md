# 🎙️ NOVA — Voice Assistant
**Python Backend + Web UI · Wake Word "Hey Nova" · Jokes & Fun Facts**

---

## Quick Start (3 Steps)

### 1. Install
```bash
pip install -r requirements.txt
```

### 2. Start the backend
```bash
python app.py
```

### 3. Open the UI
Open `nova.html` in Chrome or Edge (best speech recognition support)

---

## How It Works

```
Browser (nova.html)
  │  Wake Word detection — "Hey Nova"  (Web Speech API)
  │  Speech-to-Text                    (Web Speech API)
  │  Display response + browser TTS    (fallback)
  ▼
Python Backend (app.py :5000)
  │  Intent processing
  │  Text-to-Speech output             (pyttsx3)
  └─ JSON response → browser
```

The web UI works **even without the backend** — it has a built-in JavaScript
fallback with browser speech synthesis. The Python backend adds:
- Better TTS voice (system voices via pyttsx3)
- Extensible intent logic in Python
- Easy to add weather APIs, smart home, etc.

---

## Features

| Command | Example |
|---------|---------|
| 🎤 Wake word | *"Hey Nova"* |
| 😂 Joke | *"Tell me a joke"* / *"Make me laugh"* |
| 🤯 Fun fact | *"Give me a fun fact"* / *"Tell me something cool"* |
| 🕐 Time | *"What time is it?"* |
| 📅 Date | *"What's today's date?"* |
| 👋 Greeting | *"Hello Nova"* |
| 🔄 Another | *"Tell me another"* |

---

## Keyboard Shortcuts (Web UI)
- **Click orb** — toggle microphone on/off
- **"Hey Nova"** — wake word (auto-activates mic)
- Buttons: Random Joke / Fun Fact

---

## Extending Nova

### Add weather (OpenWeatherMap)
```python
# In app.py, inside process_command():
if "weather" in text_lower:
    import requests
    r = requests.get(f"https://api.openweathermap.org/data/2.5/weather?q=London&appid=YOUR_KEY")
    data = r.json()
    temp = data['main']['temp'] - 273.15
    msg = f"It's {temp:.0f}°C in London right now."
    speak(msg)
    return {"type": "weather", "text": msg, "emoji": "🌤️"}
```

### Add reminders
```python
import threading
if "remind me" in text_lower:
    # parse time, schedule threading.Timer
    ...
```

---

## Troubleshooting

| Issue | Fix |
|-------|-----|
| "Backend offline" | Run `python app.py` first |
| Mic not working | Use Chrome/Edge, allow microphone permission |
| Wake word not triggering | Speak clearly: *"Hey Nova"* |
| No TTS sound | Check system volume; pyttsx3 uses OS voices |
| pyttsx3 install fails on Linux | `sudo apt install espeak` |

---

## Files
```
nova_assistant/
├── app.py           # Python Flask backend
├── nova.html        # Web UI (open in browser)
├── requirements.txt # Dependencies
└── README.md
```
