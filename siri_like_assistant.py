import os
from dotenv import load_dotenv
import pyttsx3
import speech_recognition as sr
from perplexity import Perplexity
import datetime
import threading
import tkinter as tk
from tkinter import scrolledtext

# ------------------- Load API key -------------------
load_dotenv()
API_KEY = os.getenv("PERPLEXITY_API_KEY")
if not API_KEY:
    raise Exception("⚠️ Please set PERPLEXITY_API_KEY in .env file!")

client = Perplexity(api_key=API_KEY)

# ------------------- Speech setup -------------------
engine = pyttsx3.init()
engine.setProperty("rate", 170)
engine.setProperty("volume", 1.0)
voices = engine.getProperty('voices')
engine.setProperty('voice', voices[1].id if len(voices) > 1 else voices[0].id)

def speak(text):
    chat_box.configure(state="normal")
    chat_box.insert(tk.END, f"🤖 Abil: {text}\n\n")
    chat_box.see(tk.END)
    chat_box.configure(state="disabled")
    engine.say(text)
    engine.runAndWait()

# ------------------- Listening -------------------
recognizer = sr.Recognizer()

def listen():
    with sr.Microphone() as source:
        recognizer.adjust_for_ambient_noise(source, duration=0.5)
        try:
            audio = recognizer.listen(source, timeout=6, phrase_time_limit=8)
            return recognizer.recognize_google(audio).lower()
        except:
            return ""

# ------------------- Perplexity query -------------------
def ask_perplexity(question):
    try:
        completion = client.chat.completions.create(
            model="sonar-pro",
            messages=[{"role": "user", "content": question}]
        )
        return completion.choices[0].message.content
    except Exception as e:
        return f"⚠️ Error: {e}"

# ------------------- Command handling -------------------
def handle_command(cmd):
    if "time" in cmd:
        return datetime.datetime.now().strftime("It's %I:%M %p now.")
    elif "date" in cmd:
        return datetime.datetime.now().strftime("Today is %A, %d %B %Y.")
    elif "your name" in cmd:
        return "I am Abil’s Perplexity Voice Assistant!"
    else:
        return ask_perplexity(cmd)

# ------------------- Main assistant loop -------------------
def run_assistant():
    while True:
        print("Listening for wake word...")
        text = listen()
        if "hello abil" in text or "hey abil" in text:
            speak("Hello Abil! How can I help you?")
            while True:
                cmd = listen()
                if cmd == "":
                    # Optional fallback if mic fails
                    cmd = input("Type your question: ")
                if "stop" in cmd or "bye" in cmd:
                    speak("Goodbye Abil! Going back to standby.")
                    break
                response = handle_command(cmd)
                speak(response)

# ------------------- GUI -------------------
def start_voice_assistant():
    threading.Thread(target=run_assistant, daemon=True).start()

root = tk.Tk()
root.title("🎙️ Abil's Perplexity AI Assistant")
root.geometry("600x500")
root.configure(bg="#0E1111")

title = tk.Label(root, text="🎧 Abil's Perplexity AI", font=("Arial", 18, "bold"), bg="#0E1111", fg="#F7E600")
title.pack(pady=10)

chat_box = scrolledtext.ScrolledText(root, wrap=tk.WORD, width=70, height=20, bg="#1E1E1E", fg="white", font=("Arial", 11))
chat_box.pack(padx=10, pady=10)
chat_box.insert(tk.END, "Say 'Hello Abil' to activate.\n\n")
chat_box.configure(state="disabled")

start_btn = tk.Button(root, text="🎤 Start Listening", font=("Arial", 14, "bold"), bg="#F7E600", fg="#0E1111", command=start_voice_assistant)
start_btn.pack(pady=10)

root.mainloop()
