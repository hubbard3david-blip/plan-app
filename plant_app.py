import streamlit as st
import google.generativeai as genai
from PIL import Image
import json
import os

st.set_page_config(page_title="The Green Thumb Companion", page_icon="🌿", layout="wide")
DB_FILE = "my_plants_database.json"

def load_plants():
    if os.path.exists(DB_FILE):
        with open(DB_FILE, "r") as f: return json.load(f)
    return {}

def save_plants(data):
    with open(DB_FILE, "w") as f: json.dump(data, f, indent=4)

if "plants" not in st.session_state:
    st.session_state.plants = load_plants()

st.sidebar.title("🌿 Settings & Tools")
api_key = st.sidebar.text_input("Enter Gemini API Key:", type="password")

if api_key:
    genai.configure(api_key=api_key)
else:
    st.sidebar.warning("Please enter your Gemini API key to unlock the Plant Doctor photo analyzer.")

page = st.sidebar.radio("Go to:", ["My Plant Journal", "🚨 Plant Doctor (Photo Analyzer)"])

if page == "My Plant Journal":
    st.title("🌿 My Plant Journal")
    st.write("Keep track of your green babies and how to care for them.")
    
    with st.expander("➕ Add a New Plant to Your Collection"):
        with st.form("add_plant_form", clear_on_submit=True):
            plant_name = st.text_input("Plant Name (e.g., 'Monstera', 'Coconut Orchid')")
            water_schedule = st.text_input("Watering Schedule (e.g., 'Once a week', 'When top 2 inches dry')")
            light_needs = st.selectbox("Light Requirements", ["Bright Direct", "Bright Indirect", "Medium / Partial Shade", "Low Light"])
            custom_notes = st.text_area("Special Care Instructions / Notes")
            
            submitted = st.form_submit_button("Save Plant")
            if submitted:
                if plant_name:
                    st.session_state.plants[plant_name] = {"water": water_schedule, "light": light_needs, "notes": custom_notes}
                    save_plants(st.session_state.plants)
                    st.success(f"Added {plant_name} to your journal!")
                else:
                    st.error("Please give your plant a name before saving.")

    st.markdown("---")
    st.subheader("🏡 My Current Collection")
    if not st.session_state.plants:
        st.info("Your journal is empty. Add your first plant above!")
    else:
        cols = st.columns(3)
        for idx, (name, details) in enumerate(st.session_state.plants.items()):
            col = cols[idx % 3]
            with col:
                with st.container(border=True):
                    st.markdown(f"### 🪴 {name}")
                    st.markdown(f"💧 **Water:** {details['water']}")
                    st.markdown(f"☀️ **Light:** {details['light']}")
                    st.markdown(f"📝 **Notes:** {details['notes']}")
                    if st.button(f"Remove {name}", key=f"del_{name}"):
                        del st.session_state.plants[name]
                        save_plants(st.session_state.plants)
                        st.rerun()

elif page == "🚨 Plant Doctor (Photo Analyzer)":
    st.title("🚨 Plant Doctor Photo Analyzer")
    st.write("Upload a clear picture of a plant issue to get a diagnosis and fix.")

    if not api_key:
        st.info("🔑 Please enter your Gemini API key in the sidebar to use the Plant Doctor feature.")
    else:
        uploaded_file = st.file_uploader("Choose a photo...", type=["jpg", "jpeg", "png"])
        if uploaded_file is not None:
            image = Image.open(uploaded_file)
            st.image(image, caption="Uploaded Image", use_container_width=True)
            if st.button("Analyze Plant Health 🩺"):
                with st.spinner("The Plant Doctor is examining your photo..."):
                    try:
                        model = genai.GenerativeModel('gemini-1.5-flash')
                        prompt = (
                            "You are an expert botanist and master gardener. Analyze this plant photo. "
                            "1. Identify the plant if possible.\n"
                            "2. Diagnose any visible health issues (pests, diseases, nutrient deficiencies, over/under watering).\n"
                            "3. Provide a clear, actionable, step-by-step guide on how to fix the problem.\n"
                            "Keep your tone friendly, encouraging, and easy for a home gardener to understand."
                        )
                        response = model.generate_content([prompt, image])
                        st.markdown("---")
                        st.subheader("📋 Doctor's Diagnosis & Prescription")
                        st.write(response.text)
                    except Exception as e:
                        st.error(f"An error occurred during analysis: {e}")
