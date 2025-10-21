# use this command: vscode code->view->terminal  #
# coomand is : & "C:\Users\thesa\AppData\Roaming\Python\Python310\Scripts\streamlit.exe" run minispeech.py  #
import streamlit as st
import pyaudio
import wave
import speech_recognition as sr
import os
import webbrowser
from gtts import gTTS
import threading
import time
from googletrans import Translator

# ---------- Utility Functions ---------- #

def remove_audio_file(filename):
    if os.path.exists(filename):
        os.remove(filename)

# Recorder class to handle start/stop recording with pyaudio
class AudioRecorder:
    def __init__(self, filename="audio.wav", channels=1, rate=44100, chunk=1024):
        self.filename = filename
        self.channels = channels
        self.rate = rate
        self.chunk = chunk
        self.frames = []
        self.is_recording = False
        self.p = None
        self.stream = None
        self.thread = None

    def start_recording(self):
        self.frames = []
        self.is_recording = True
        self.p = pyaudio.PyAudio()
        self.stream = self.p.open(format=pyaudio.paInt16,
                                  channels=self.channels,
                                  rate=self.rate,
                                  input=True,
                                  frames_per_buffer=self.chunk)
        self.thread = threading.Thread(target=self.record)
        self.thread.start()

    def record(self):
        while self.is_recording:
            data = self.stream.read(self.chunk, exception_on_overflow=False)
            self.frames.append(data)

    def stop_recording(self):
        self.is_recording = False
        self.thread.join()
        self.stream.stop_stream()
        self.stream.close()
        self.p.terminate()
        wf = wave.open(self.filename, 'wb')
        wf.setnchannels(self.channels)
        wf.setsampwidth(self.p.get_sample_size(pyaudio.paInt16))
        wf.setframerate(self.rate)
        wf.writeframes(b''.join(self.frames))
        wf.close()

def recognize_speech(filename, language):
    recognizer = sr.Recognizer()
    with sr.AudioFile(filename) as source:
        audio_data = recognizer.record(source)
        try:
            text = recognizer.recognize_google(audio_data, language=language)
            return text
        except sr.UnknownValueError:
            return "❌ Unable to recognize speech."
        except sr.RequestError:
            return "⚠ Speech recognition service unavailable."

def google_search(query):
    try:
        chrome_path = "C:/Program Files/Google/Chrome/Application/chrome.exe %s"
        webbrowser.get(chrome_path).open_new_tab(f"https://www.google.com/search?q={query}")
    except:
        webbrowser.open_new_tab(f"https://www.google.com/search?q={query}")

def text_to_speech(text, language):
    try:
        tts = gTTS(text=text, lang=language)
        audio_path = "output.mp3"
        tts.save(audio_path)
        # Play using OS default player (works on Windows)
        if os.name == 'nt':
            os.system(f'start {audio_path}')
        else:
            # For other OS like macOS or Linux, fallback to playsound
            import playsound
            playsound.playsound(audio_path)
        # Optionally, do not delete immediately to allow playback
    except Exception as e:
        st.error(f"Error in text-to-speech: {e}")

def translate_text(text, source_language, target_language):
    translator = Translator()
    try:
        translation = translator.translate(text, src=source_language, dest=target_language)
        return translation.text
    except Exception as e:
        return f"Translation error: {e}"

# ---------- Streamlit App ---------- #

st.set_page_config(page_title="Intelligent Speech Recognition", layout="centered")
st.title("🧠 An Intelligent Automation of Speech Recognition")

st.markdown("Select one of the options below to use speech, search, translation, or voice output features.")

option = st.radio(
    "Choose an option:",
    ["Recognize Speech", "Search", "Text-to-Speech", "Translate Text"]
)

# Initialize session state variables for recorder instances and recording flags
if "recorder" not in st.session_state:
    st.session_state.recorder = None
if "recording" not in st.session_state:
    st.session_state.recording = False

# -------- Recognize Speech -------- #
if option == "Recognize Speech":
    st.subheader("🎙 Speech Recognition")
    language_dict = {"English (en)": "en", "Hindi (hi)": "hi", "Telugu (te)": "te"}
    language = st.selectbox("Select Language:", list(language_dict.keys()))

    audio_filename = "recognized_audio.wav"

    if st.session_state.recorder is None:
        st.session_state.recorder = AudioRecorder(filename=audio_filename)

    col1, col2 = st.columns(2)

    with col1:
        if st.button("▶ Start Recording") and not st.session_state.recording:
            remove_audio_file(audio_filename)
            st.session_state.recorder = AudioRecorder(filename=audio_filename)
            st.session_state.recorder.start_recording()
            st.session_state.recording = True
            st.success("Recording started... Speak now!")

    with col2:
        if st.button("■ Stop Recording") and st.session_state.recording:
            st.session_state.recorder.stop_recording()
            st.session_state.recording = False
            st.success("Recording stopped.")

            st.audio(audio_filename)
            recognized_text = recognize_speech(audio_filename, language=language_dict[language])
            st.write("Recognized Text:")
            st.write(recognized_text)

# -------- Search -------- #
elif option == "Search":
    st.subheader("🔍 Search Using Speech")
    language_dict = {"English (en)": "en", "Hindi (hi)": "hi", "Telugu (te)": "te"}
    language = st.selectbox("Select Language:", list(language_dict.keys()))

    audio_filename = "search_audio.wav"

    if "search_recorder" not in st.session_state:
        st.session_state.search_recorder = None
    if "search_recording" not in st.session_state:
        st.session_state.search_recording = False

    if st.session_state.search_recorder is None:
        st.session_state.search_recorder = AudioRecorder(filename=audio_filename)

    col1, col2 = st.columns(2)

    with col1:
        if st.button("▶ Start Recording Search") and not st.session_state.search_recording:
            remove_audio_file(audio_filename)
            st.session_state.search_recorder = AudioRecorder(filename=audio_filename)
            st.session_state.search_recorder.start_recording()
            st.session_state.search_recording = True
            st.success("Recording started... Speak your search query now!")

    with col2:
        if st.button("■ Stop Recording Search") and st.session_state.search_recording:
            st.session_state.search_recorder.stop_recording()
            st.session_state.search_recording = False
            st.success("Recording stopped.")

            st.audio(audio_filename)
            recognized_text = recognize_speech(audio_filename, language=language_dict[language])
            if recognized_text and "Unable" not in recognized_text:
                st.success(f"You said: {recognized_text}")
                st.info("Opening browser for Google search...")
                google_search(recognized_text)
            else:
                st.warning("Could not understand the speech. Please try again.")

# -------- Text to Speech -------- #
elif option == "Text-to-Speech":
    st.subheader("🗣 Convert Text to Speech")
    text_input = st.text_area("Enter the text:")
    language_dict = {"English (en)": "en", "Hindi (hi)": "hi", "Telugu (te)": "te"}
    language = st.selectbox("Select Language:", list(language_dict.keys()))

    if st.button("▶ Speak"):
        if text_input.strip():
            text_to_speech(text_input, language_dict[language])
        else:
            st.warning("Please enter some text to convert to speech.")

# -------- Translate Text -------- #
elif option == "Translate Text":
    st.subheader("🌐 Translate Text or Audio Between Languages")
    translate_mode = st.radio("Select Mode:", ["Text Translate", "Audio Translate"])
    language_dict = {"English (en)": "en", "Hindi (hi)": "hi", "Telugu (te)": "te"}

    source_lang = st.selectbox("From Language:", list(language_dict.keys()))
    target_lang = st.selectbox("To Language:", list(language_dict.keys()))

    if translate_mode == "Text Translate":
        text_input = st.text_area("Enter the text you want to translate:")
        if st.button("🔁 Translate"):
            if text_input.strip():
                result = translate_text(text_input, language_dict[source_lang], language_dict[target_lang])
                st.success("Translated Text:")
                st.write(result)
            else:
                st.warning("Please enter text to translate.")
    else:  # Audio Translate
        audio_filename = "translate_audio.wav"

        if "translate_recorder" not in st.session_state:
            st.session_state.translate_recorder = None
        if "translate_recording" not in st.session_state:
            st.session_state.translate_recording = False

        if st.session_state.translate_recorder is None:
            st.session_state.translate_recorder = AudioRecorder(filename=audio_filename)

        col1, col2 = st.columns(2)

        with col1:
            if st.button("▶ Start Recording Translate") and not st.session_state.translate_recording:
                remove_audio_file(audio_filename)
                st.session_state.translate_recorder = AudioRecorder(filename=audio_filename)
                st.session_state.translate_recorder.start_recording()
                st.session_state.translate_recording = True
                st.success("Recording started... Speak now!")

        with col2:
            if st.button("■ Stop Recording Translate") and st.session_state.translate_recording:
                st.session_state.translate_recorder.stop_recording()
                st.session_state.translate_recording = False
                st.success("Recording stopped.")

                st.audio(audio_filename)
                recognized_text = recognize_speech(audio_filename, language=language_dict[source_lang])
                if recognized_text and "Unable" not in recognized_text:
                    st.info(f"Recognized Text: {recognized_text}")
                    result = translate_text(recognized_text, language_dict[source_lang], language_dict[target_lang])
                    st.success("Translated Text:")
                    st.write(result)
                else:
                    st.warning("Could not understand the speech. Please try again.")
