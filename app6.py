import pytesseract
from PIL import Image
from gtts import gTTS
from deep_translator import GoogleTranslator
import os
import streamlit as st
import speech_recognition as sr
import tempfile

# Set the path to the Tesseract executable
if os.name == 'nt':  # Windows
    pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
else:  # Linux (Docker/Streamlit Sharing)
    pytesseract.pytesseract.tesseract_cmd = '/usr/bin/tesseract'

# Initialize session state
if 'ocr_lang' not in st.session_state:
    st.session_state.ocr_lang = "English (eng)"
if 'out_lang' not in st.session_state:
    st.session_state.out_lang = "English (en)"
if 'processing_steps' not in st.session_state:
    st.session_state.processing_steps = []

def reset_processing():
    st.session_state.processing_steps = []

def extract_text_from_image(image_path, lang='eng'):
    """Extract text from image using OCR"""
    try:
        img = Image.open(image_path)
        text = pytesseract.image_to_string(img, lang=lang)
        return text.strip() if text else "No text could be extracted"
    except Exception as e:
        return f"OCR Error: {str(e)}"

def translate_text(text, dest_language='en'):
    """Translate text to target language with chunking"""
    if not text.strip():
        return text
    
    try:
        if len(text) <= 5000:
            return GoogleTranslator(source='auto', target=dest_language).translate(text)
        
        paragraphs = [p for p in text.split('\n\n') if p.strip()]
        translated = []
        
        for para in paragraphs:
            if len(para) > 5000:
                sentences = [s for s in para.split('. ') if s]
                trans_sentences = []
                for sent in sentences:
                    try:
                        trans = GoogleTranslator(source='auto', target=dest_language).translate(sent + ('' if sent.endswith('.') else '.'))
                        trans_sentences.append(trans)
                    except:
                        trans_sentences.append(sent)
                translated.append(' '.join(trans_sentences))
            else:
                try:
                    trans = GoogleTranslator(source='auto', target=dest_language).translate(para)
                    translated.append(trans)
                except:
                    translated.append(para)
        
        return '\n\n'.join(translated)
    
    except Exception as e:
        return f"Translation Error: {str(e)}"

def summarize_text(text, num_paragraphs=3):
    """Summarize text by extracting first few paragraphs"""
    paragraphs = [p for p in text.split('\n\n') if p.strip()]
    return '\n\n'.join(paragraphs[:num_paragraphs]) if len(paragraphs) > num_paragraphs else text

def text_to_speech(text, language='en'):
    """Convert text to speech"""
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix='.mp3') as fp:
            tts = gTTS(text=text, lang=language, slow=False)
            tts.save(fp.name)
            return fp.name
    except Exception as e:
        st.error(f"Audio Error: {str(e)}")
        return None

def recognize_and_match_language(language_options, language_type="OCR"):
    """Recognize speech and match with language options"""
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        st.info(f"Speak your {language_type} language choice now...")
        try:
            audio = recognizer.listen(source, timeout=5)
            spoken_text = recognizer.recognize_google(audio).lower()
            st.success(f"You said: {spoken_text}")
            
            for lang_name in language_options:
                if spoken_text in lang_name.lower():
                    return lang_name
            
            st.error("No matching language found")
            return None
            
        except sr.WaitTimeoutError:
            st.error("Listening timed out")
            return None
        except Exception as e:
            st.error(f"Recognition Error: {str(e)}")
            return None

def main():
    st.set_page_config(page_title="OCR Translator", layout="centered")
    st.title("📄 OCR Translator with Voice Control 🎙️")
    st.write("Upload an image and see each processing step displayed sequentially")
    
    # Center the main content
    with st.container():
        col1, col2, col3 = st.columns([1, 6, 1])
        with col2:
            # Language options
            ocr_languages = {
                "English (eng)": "eng",
                "French (fra)": "fra",
                "Spanish (spa)": "spa",
                "German (deu)": "deu",
                "Chinese (chi_sim)": "chi_sim",
                "Japanese (jpn)": "jpn",
                "Korean (kor)": "kor",
                "Arabic (ara)": "ara"
            }
            
            output_languages = {
                "English (en)": "en",
                "French (fr)": "fr",
                "Spanish (es)": "es",
                "German (de)": "de",
                "Chinese (zh)": "zh",
                "Japanese (ja)": "ja",
                "Korean (ko)": "ko",
                "Arabic (ar)": "ar"
            }

            # File upload
            uploaded_file = st.file_uploader("Upload Image", type=["jpg", "jpeg", "png"], on_change=reset_processing)
            
            if uploaded_file:
                st.image(uploaded_file, caption="Uploaded Image", width=400)
                
                # Language selection
                st.subheader("Language Settings")
                col_l1, col_l2 = st.columns(2)
                with col_l1:
                    st.session_state.ocr_lang = st.selectbox(
                        "OCR Language (Source)",
                        options=list(ocr_languages.keys()),
                        index=list(ocr_languages.keys()).index(st.session_state.ocr_lang)
                    )
                    if st.button("🎤 Speak OCR Language"):
                        matched = recognize_and_match_language(ocr_languages, "OCR")
                        if matched:
                            st.session_state.ocr_lang = matched
                            st.rerun()
                
                with col_l2:
                    st.session_state.out_lang = st.selectbox(
                        "Output Language",
                        options=list(output_languages.keys()),
                        index=list(output_languages.keys()).index(st.session_state.out_lang)
                    )
                    if st.button("🎤 Speak Output Language"):
                        matched = recognize_and_match_language(output_languages, "Output")
                        if matched:
                            st.session_state.out_lang = matched
                            st.rerun()
                
                # Additional options
                generate_audio = st.checkbox("Generate Audio Output", value=True)
                show_summary = st.checkbox("Show Summary", value=True)

                # Process button
                if st.button("✨ Process Image", type="primary", use_container_width=True):
                    reset_processing()
                    
                    # Step 1: OCR Extraction
                    with st.spinner("Extracting text with OCR..."):
                        extracted_text = extract_text_from_image(
                            uploaded_file,
                            ocr_languages[st.session_state.ocr_lang]
                        )
                        st.session_state.processing_steps.append({
                            'name': 'OCR Extraction',
                            'content': extracted_text,
                            'type': 'text',
                            'language': st.session_state.ocr_lang
                        })
                    
                    # Step 2: Translation
                    if ocr_languages[st.session_state.ocr_lang] != output_languages[st.session_state.out_lang]:
                        with st.spinner("Translating text..."):
                            translated_text = translate_text(
                                extracted_text,
                                output_languages[st.session_state.out_lang]
                            )
                            st.session_state.processing_steps.append({
                                'name': 'Translation',
                                'content': translated_text,
                                'type': 'text',
                                'language': st.session_state.out_lang
                            })
                    else:
                        st.session_state.processing_steps.append({
                            'name': 'Translation',
                            'content': "Source and target languages are the same - no translation needed",
                            'type': 'text'
                        })
                    
                    # Step 3: Summarization
                    if show_summary:
                        with st.spinner("Generating summary..."):
                            text_to_summarize = translated_text if 'translated_text' in locals() else extracted_text
                            summary = summarize_text(text_to_summarize)
                            st.session_state.processing_steps.append({
                                'name': 'Summary',
                                'content': summary,
                                'type': 'text',
                                'language': st.session_state.out_lang
                            })
                    
                    # Step 4: Audio Generation
                    if generate_audio:
                        with st.spinner("Creating audio..."):
                            text_for_audio = summary if show_summary else (translated_text if 'translated_text' in locals() else extracted_text)
                            audio_file = text_to_speech(
                                text_for_audio,
                                output_languages[st.session_state.out_lang]
                            )
                            if audio_file:
                                st.session_state.processing_steps.append({
                                    'name': 'Audio Output',
                                    'content': audio_file,
                                    'type': 'audio'
                                })
            
                # Display processing steps in a centered, attractive manner
                if st.session_state.processing_steps:
                    st.subheader("Processing Results")
                    for step in st.session_state.processing_steps:
                        with st.expander(f"🔹 {step['name']}", expanded=True):
                            if 'language' in step:
                                st.caption(f"Language: {step['language']}")
                            
                            if step['type'] == 'text':
                                st.text_area(
                                    "Result",
                                    step['content'],
                                    height=200,
                                    label_visibility="collapsed"
                                )
                            elif step['type'] == 'audio':
                                st.audio(step['content'])
                                with open(step['content'], "rb") as f:
                                    st.download_button(
                                        "Download Audio",
                                        f,
                                        file_name="output.mp3",
                                        mime="audio/mp3",
                                        use_container_width=True
                                    )

if __name__ == "__main__":
    main()
