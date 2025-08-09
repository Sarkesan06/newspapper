import pytesseract
from PIL import Image
from gtts import gTTS
import os

# Set the path to the Tesseract executable
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

# Function to extract text from image using OCR with the selected language
def extract_text_from_image(image_path, lang='eng'):
    """
    Extracts text from an image using pytesseract OCR. 
    Supports multiple languages (e.g., 'eng' for English, 'fra' for French, etc.).
    """
    try:
        # Open the image file
        img = Image.open(image_path)
        
        # Use pytesseract to extract text from the image in the specified language
        extracted_text = pytesseract.image_to_string(img, lang=lang)
        
        if not extracted_text.strip():
            raise ValueError("No text could be extracted from the image.")
        
        return extracted_text
    except Exception as e:
        print(f"Error extracting text from image: {e}")
        return None

# Improved summarization: Taking the first few paragraphs as summary
def long_summarize(text, num_paragraphs=5):
    """
    Summarizes the text by taking the first few paragraphs.
    """
    paragraphs = text.split('\n\n')  # Split the text into paragraphs
    summary = '\n\n'.join(paragraphs[:num_paragraphs])  # Join the first 'num_paragraphs' paragraphs
    return summary

# Function to convert text to speech in the specified language
def text_to_speech(text, language='en'):
    """
    Converts the input text to speech in the specified language.
    Returns the path to the saved audio file.
    """
    tts = gTTS(text=text, lang=language, slow=False)
    audio_file = "output.mp3"
    tts.save(audio_file)
    return audio_file

# Main function to run the OCR, summarize, and convert text to speech
def main():
    """
    Extracts text from the image, summarizes it, and converts the summary to speech.
    Prompts the user to input OCR and TTS languages, and displays them in the output.
    """
    # Hardcoded image path
    image_path = r'D:\Delta Headlines\0e8716f5-03a9-4a7f-aca9-e0941bb48442.jpg'  # Replace with your image file path
    
    # Prompt the user to input OCR and TTS languages
    ocr_language = input("Enter the OCR language (e.g., 'eng' for English, 'fra' for French): ").strip()
    tts_language = input("Enter the TTS language (e.g., 'en' for English, 'fr' for French): ").strip()
    
    # Print OCR and TTS languages
    print(f"\nOCR Language: {ocr_language}")
    print(f"TTS Language: {tts_language}")
    
    # Extract text from the image using the specified OCR language
    extracted_text = extract_text_from_image(image_path, lang=ocr_language)
    
    if extracted_text:
        print("\nExtracted Text:\n", extracted_text)
        
        # Summarize the extracted text by taking the first 5 paragraphs
        summary = long_summarize(extracted_text)
        print("\nSummary:\n", summary)
        
        # Convert the summary to speech in the specified language
        audio_file = text_to_speech(summary, tts_language)
        print(f"\nText-to-speech audio saved as '{audio_file}'.")
        
        # Play the audio file
        os.system(f"start {audio_file}")  # For Windows, on Mac/Linux use 'open' or 'xdg-open'
    else:
        print("No text was extracted from the image.")

# Run the program
if __name__ == "__main__":
    main()
