import pytesseract
from PIL import Image
from gtts import gTTS
from deep_translator import GoogleTranslator
import os
import streamlit as st
import speech_recognition as sr
import numpy as np
import noisereduce as nr
import tempfile
from audio_recorder_streamlit import audio_recorder

# Set Tesseract path
if os.name == 'nt':
    pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
else:
    pytesseract.pytesseract.tesseract_cmd = '/usr/bin/tesseract'

# Initialize session state
if 'ocr_lang' not in st.session_state:
    st.session_state.ocr_lang = "English (eng)"
if 'out_lang' not in st.session_state:
    st.session_state.out_lang = "English (en)"
if 'audio_file' not in st.session_state:
    st.session_state.audio_file = None
if 'listening' not in st.session_state:
    st.session_state.listening = False

def extract_text_from_image(image_path, lang='eng'):
    """Extract text from image using OCR"""
    img = Image.open(image_path)
    return pytesseract.image_to_string(img, lang=lang)

def translate_text(text, dest_language='en'):
    """Translate text to target language"""
    try:
        return GoogleTranslator(source='auto', target=dest_language).translate(text)
    except Exception as e:
        st.error(f"Translation error: {str(e)}")
        return text

def text_to_speech(text, language='en'):
    """Convert text to speech"""
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as fp:
            tts = gTTS(text=text, lang=language, slow=False)
            tts.save(fp.name)
            return fp.name
    except Exception as e:
        st.error(f"Audio error: {str(e)}")
        return None

def recognize_speech():
    """Recognize speech from audio"""
    recognizer = sr.Recognizer()
    audio_file = "temp_audio.wav"
    
    try:
        with sr.AudioFile(audio_file) as source:
            audio = recognizer.record(source)
            return recognizer.recognize_google(audio).lower()
    except Exception as e:
        st.error(f"Speech recognition failed: {str(e)}")
        return None

def match_language(spoken_text, language_options):
    """Match spoken text to language options"""
    best_match = None
    highest_score = 0
    
    for option in language_options.keys():
        option_lower = option.lower()
        score = sum(1 for word in spoken_text.split() 
                   if word in option_lower)
        if score > highest_score:
            highest_score = score
            best_match = option
            
    return best_match

def main():
    st.title("📄 OCR Translator with Voice Control 🎙️")
    
    # Language options
    ocr_languages = {
        "English (eng)": "eng",
        "French (fra)": "fra",
        "Spanish (spa)": "spa",
        "German (deu)": "deu",
        "Chinese (chi_tra)": "chi_tra",
        "Japanese (jpn)": "jpn",
        "Korean (kor)": "kor",
        "Arabic (ara)": "ara",
    }
    
    output_languages = {
        "English (en)": "en",
        "Japanese (ja)": "ja",
        "French (fr)": "fr",
        "Spanish (es)": "es",
        "German (de)": "de",
        "Chinese (zh)": "zh",
        "Japanese (ja)": "ja",
        "Korean (ko)": "ko",
        "Arabic (ar)": "ar",
    }

    # File upload
    uploaded_file = st.file_uploader("Upload Image", type=["jpg", "jpeg", "png"])
    
    if uploaded_file:
        st.image(Image.open(uploaded_file), caption="Uploaded Image")
        
        # OCR Language Selection
        st.subheader("Source Language (OCR)")
        col1, col2 = st.columns([3, 1])
        with col1:
            ocr_lang = st.selectbox(
                "Select OCR Language",
                options=list(ocr_languages.keys()),
                index=list(ocr_languages.keys()).index(st.session_state.ocr_lang)
            )
        with col2:
            st.write("")
            st.write("")
            if st.button("🎤 Speak OCR Language"):
                st.session_state.listening = True
                st.warning("Listening... Speak now!")
                
                # Record audio
                audio_bytes = audio_recorder(text="", pause_threshold=5)
                
                if audio_bytes:
                    with open("temp_audio.wav", "wb") as f:
                        f.write(audio_bytes)
                    
                    spoken_text = recognize_speech()
                    if spoken_text:
                        st.success(f"You said: {spoken_text}")
                        matched = match_language(spoken_text, ocr_languages)
                        if matched:
                            st.session_state.ocr_lang = matched
                            st.rerun()
                
                st.session_state.listening = False

        # Output Language Selection
        st.subheader("Target Language (Output)")
        col1, col2 = st.columns([3, 1])
        with col1:
            out_lang = st.selectbox(
                "Select Output Language",
                options=list(output_languages.keys()),
                index=list(output_languages.keys()).index(st.session_state.out_lang)
            )
        with col2:
            st.write("")
            st.write("")
            if st.button("🎤 Speak Output Language"):
                st.session_state.listening = True
                st.warning("Listening... Speak now!")
                
                audio_bytes = audio_recorder(text="", pause_threshold=5)
                
                if audio_bytes:
                    with open("temp_audio.wav", "wb") as f:
                        f.write(audio_bytes)
                    
                    spoken_text = recognize_speech()
                    if spoken_text:
                        st.success(f"You said: {spoken_text}")
                        matched = match_language(spoken_text, output_languages)
                        if matched:
                            st.session_state.out_lang = matched
                            st.rerun()
                
                st.session_state.listening = False

        # Process Image
        if st.button("✨ Process Image"):
            with st.spinner("Processing..."):
                # OCR
                text = extract_text_from_image(
                    uploaded_file,
                    ocr_languages[st.session_state.ocr_lang]
                )
                
                st.subheader("Extracted Text")
                st.text_area("OCR Result", text, height=200)
                
                # Translation
                if ocr_languages[st.session_state.ocr_lang] != output_languages[st.session_state.out_lang]:
                    translated = translate_text(
                        text,
                        output_languages[st.session_state.out_lang]
                    )
                    st.subheader("Translation")
                    st.text_area("Translated Text", translated, height=200)
                else:
                    st.warning("Source and target languages are the same")
                    translated = text
                
                # Audio
                if st.checkbox("Generate Audio"):
                    audio_file = text_to_speech(
                        translated,
                        output_languages[st.session_state.out_lang]
                    )
                    if audio_file:
                        st.audio(audio_file)
                        with open(audio_file, "rb") as f:
                            st.download_button(
                                "Download Audio",
                                f,
                                file_name="translation.mp3"
                            )
                        try:
                            os.unlink(audio_file)
                        except:
                            pass

if __name__ == "__main__":
    main()
