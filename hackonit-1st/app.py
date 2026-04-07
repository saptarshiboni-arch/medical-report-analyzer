import streamlit as st
import os
import json
from PIL import Image
import pytesseract
from gtts import gTTS
from utils.agent import StrictMedicalAnalyzer

# --- UI Setup ---
st.set_page_config(page_title="Medical Report Analyzer", layout="wide")

# This mimics your "static" folder needs
STATIC_FOLDER = 'static'
os.makedirs(STATIC_FOLDER, exist_ok=True)

# --- Your Original Analysis Logic (Restored) ---
def analyze_report(medical_report):
    try:
        analyzer = StrictMedicalAnalyzer(medical_report)
        response = analyzer.run()
        result = json.loads(response)
        
        # Helper functions from your original code
        def get_value(key, default='Not mentioned'):
            value = result.get(key, '')
            return value if value and str(value).strip() else default
        
        def get_list(key, default='Not mentioned'):
            items = result.get(key, [])
            if not items: return default
            filtered = [str(item).strip() for item in items if item and str(item).strip()]
            return ', '.join(filtered) if filtered else default

        # Restoring your specific Medicines formatting logic
        medicines_formatted = []
        medicines_list = result.get('medicines', [])
        if medicines_list:
            for med in medicines_list:
                if isinstance(med, dict):
                    name = med.get('name', 'Unknown')
                    dosage = med.get('dosage', 'Not specified')
                    duration = med.get('duration', 'Not specified')
                    medicines_formatted.append(f"{name} - {dosage} for {duration}")
                else:
                    medicines_formatted.append(str(med))
        
        medicines_text = '; '.join(medicines_formatted) if medicines_formatted else 'Not mentioned'

        # --- THE INTERFACE YOU LIKE ---
        # Displaying it in a clean, structured way similar to your result.html
        st.markdown(f"""
        ### 📋 Patient Information
        **Name:** {get_value('name')} | **Age:** {get_value('age')} | **Gender:** {get_value('gender')}
        
        ---
        ### 🩺 Diagnosis & Symptoms
        **Diagnosis:** {get_value('diagnosis')}
        **Symptoms:** {get_list('symptoms')}
        
        ### 💊 Treatment
        **Medicines:** {medicines_text}
        
        ### 💡 Advice & Warnings
        **Report Advice:** {get_list('report_advice')}
        **AI Advice:** {get_list('ai_advice')}
        **Warnings:** {get_list('warnings')}
        
        ### 📝 Summary
        {get_value('summary')}
        """)
        
        return response
    except Exception as e:
        st.error(f"Error in analysis: {str(e)}")
        return None

# --- Main Page ---
st.title("Medical Report Analyzer")

uploaded_file = st.file_uploader("Upload your report (Image or Text)", type=['txt', 'jpg', 'jpeg', 'png'])

if uploaded_file:
    with st.spinner("Analyzing..."):
        # Handle file types
        if uploaded_file.type.startswith('image'):
            img = Image.open(uploaded_file)
            st.image(img, width=300)
            text = pytesseract.image_to_string(img)
        else:
            text = uploaded_file.read().decode("utf-8")

        # Run the logic
        full_response = analyze_report(text)
        
        # Audio Player (Restored)
        if full_response:
            audio_path = os.path.join(STATIC_FOLDER, 'output.mp3')
            tts = gTTS(text=full_response, lang='en')
            tts.save(audio_path)
            st.audio(audio_path)