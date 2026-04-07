import streamlit as st
import os
import json
from PIL import Image
import pytesseract
from gtts import gTTS
from utils.agent import StrictMedicalAnalyzer

# --- CONFIGURATION ---
st.set_page_config(page_title="Medical Analyzer", layout="centered")

# Streamlit handles file uploads in memory, no need for UPLOAD_FOLDER
STATIC_FOLDER = 'static'
os.makedirs(STATIC_FOLDER, exist_ok=True)

# --- HELPER FUNCTIONS ---

def speak_text(text):
    try:
        audio_path = os.path.join(STATIC_FOLDER, 'output.mp3')
        tts = gTTS(text=text, lang='en', slow=False)
        tts.save(audio_path)
        return audio_path
    except Exception as e:
        st.error(f"Error generating speech: {e}")
        return None

def analyze_report(medical_report):
    try:
        # Use Streamlit Secrets for your API keys inside your analyzer
        analyzer = StrictMedicalAnalyzer(medical_report)
        response = analyzer.run()
        
        result = json.loads(response)
        
        # UI Helper for "Not mentioned"
        def get_val(key):
            val = result.get(key)
            return val if val and str(val).strip() else "Not mentioned"

        # Construct the Display
        st.subheader("Analysis Results")
        col1, col2 = st.columns(2)
        with col1:
            st.write(f"**Name:** {get_val('name')}")
            st.write(f"**Age:** {get_val('age')}")
        with col2:
            st.write(f"**Gender:** {get_val('gender')}")
            st.write(f"**Diagnosis:** {get_val('diagnosis')}")

        st.info(f"**Summary:** {get_val('summary')}")
        
        st.write("**Medicines:**")
        st.write(result.get('medicines', 'None listed'))
        
        st.warning(f"**Warnings:** {result.get('warnings', 'None')}")
        
        return response # Return raw text for the audio generator
    except Exception as e:
        st.error(f"Analysis failed: {e}")
        return None

# --- MAIN UI ---
st.title("🩺 Medical Report Analyzer")
st.write("Upload an image or text file of your medical report.")

uploaded_file = st.file_uploader("Choose a file", type=['txt', 'jpg', 'jpeg', 'png', 'bmp', 'tiff'])

if uploaded_file is not None:
    # Process File
    with st.spinner('Processing report...'):
        file_extension = uploaded_file.name.split('.')[-1].lower()
        
        if file_extension in ['txt']:
            report_text = uploaded_file.read().decode("utf-8")
        else:
            # Image OCR
            image = Image.open(uploaded_file)
            st.image(image, caption="Uploaded Image", use_container_width=True)
            report_text = pytesseract.image_to_string(image)

        # Run Analysis
        analysis_text = analyze_report(report_text)

        if analysis_text:
            # Handle Audio
            audio_file = speak_text(analysis_text)
            if audio_file:
                st.audio(audio_file)