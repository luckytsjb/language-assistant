import sounddevice as sd
import numpy as np
import io
import base64
import requests
import os
from scipy.io.wavfile import write

API_KEY = "AIzaSyCY-IQwrkUTEqKABqpahVKzoE7w_Aj9R0A"

# Wake words
wake_words = {
    "hello": "en-IN",
    "namaste": "hi-IN",
    "namaskaram": "te-IN",
    "vanakkam": "ta-IN",
    "namaskara": "kn-IN"
}

# Greetings
greetings = {
    "en-IN": "Hello, how can I help you?",
    "hi-IN": "नमस्ते, मैं आपकी कैसे सहायता कर सकता हूँ?",
    "te-IN": "నమస్కారం, నేను మీకు ఎలా సహాయం చేయగలను?",
    "ta-IN": "வணக்கம், நான் உங்களுக்கு எப்படி உதவலாம்?",
    "kn-IN": "ನಮಸ್ಕಾರ, ನಾನು ನಿಮಗೆ ಹೇಗೆ ಸಹಾಯ ಮಾಡಬಹುದು?",
    "ml-IN": "നമസ്കാരം, ഞാൻ നിങ്ങളെ എങ്ങനെ സഹായിക്കാം?"
}

# Train database
trains = {

    "hyderabad": {
        "train_name": "Hyderabad Express",
        "arrival": "06:00 AM",
        "departure": "06:10 AM",
        "platform": "3"
    },

    "chennai": {
        "train_name": "Chennai Superfast",
        "arrival": "07:30 AM",
        "departure": "07:40 AM",
        "platform": "2"
    },

    "guntur": {
        "train_name": "Guntur Passenger",
        "arrival": "11:00 AM",
        "departure": "11:10 AM",
        "platform": "5"
    },

    "visakhapatnam": {
        "train_name": "Vizag Express",
        "arrival": "09:15 AM",
        "departure": "09:25 AM",
        "platform": "4"
    }
}

# -------------------
# Record Audio
# -------------------
def record_audio(duration=4, sample_rate=16000):

    print("Listening...")

    audio = sd.rec(int(duration * sample_rate),
                   samplerate=sample_rate,
                   channels=1,
                   dtype='int16')

    sd.wait()

    with io.BytesIO() as buffer:
        write(buffer, sample_rate, audio)
        return buffer.getvalue()

# -------------------
# Speech to Text
# -------------------
def speech_to_text(audio_bytes, language):

    audio_base64 = base64.b64encode(audio_bytes).decode()

    url = f"https://speech.googleapis.com/v1/speech:recognize?key={API_KEY}"

    data = {
        "config": {
            "encoding": "LINEAR16",
            "sampleRateHertz": 16000,
            "languageCode": language
        },
        "audio": {
            "content": audio_base64
        }
    }

    r = requests.post(url, json=data)

    result = r.json()

    try:
        return result['results'][0]['alternatives'][0]['transcript']
    except:
        return ""

# -------------------
# Translate
# -------------------
def translate(text, target):

    url = f"https://translation.googleapis.com/language/translate/v2?key={API_KEY}"

    data = {
        "q": text,
        "target": target
    }

    r = requests.post(url, data=data)

    return r.json()['data']['translations'][0]['translatedText']

# -------------------
# Text to Speech
# -------------------
def speak(text, language):

    url = f"https://texttospeech.googleapis.com/v1/text:synthesize?key={API_KEY}"

    data = {
        "input": {"text": text},
        "voice": {"languageCode": language},
        "audioConfig": {"audioEncoding": "MP3"}
    }

    r = requests.post(url, json=data)

    audio = base64.b64decode(r.json()['audioContent'])

    with open("response.mp3", "wb") as f:
        f.write(audio)

    os.system("start response.mp3")

# -------------------
# Train Query Logic
# -------------------
def find_train_info(text):

    text = text.lower()

    for city in trains:

        if city in text:

            train = trains[city]

            if "platform" in text:
                return f"The train to {city} arrives on platform {train['platform']}."

            elif "time" in text or "when" in text:
                return f"{train['train_name']} arrives at {train['arrival']}."

            else:
                return f"{train['train_name']} to {city} arrives at {train['arrival']} on platform {train['platform']}."

    return "Please tell the destination city."

# -------------------
# Detect Wake Word
# -------------------
def detect_wake_word():

    audio = record_audio()

    text = speech_to_text(audio, "en-IN")

    print("Heard:", text)

    text = text.lower()

    for word in wake_words:

        if word in text:
            print("Wake word detected:", word)
            return wake_words[word]

    return None

# -------------------
# MAIN PROGRAM
# -------------------
while True:

    print("\nWaiting for wake word...")

    language = detect_wake_word()

    if language:

        speak(greetings.get(language, "Hello, how can I help you?"), language)

        audio = record_audio()

        question = speech_to_text(audio, language)

        print("User:", question)

        english = translate(question, "en")

        answer = find_train_info(english)

        response = translate(answer, language.split("-")[0])

        print("Assistant:", response)

        speak(response, language)