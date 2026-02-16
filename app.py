import os
from dotenv import load_dotenv
import streamlit as st
import google.generativeai as genai
from PIL import Image
import time

load_dotenv()

api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("GENAI_API_KEY")

if api_key:
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel("gemini-2.5-flash")
else:
    model = None

st.set_page_config(
    page_title="Historical Artifact Description",
    page_icon="🏺",
    layout="centered"
)

st.title("🏺Historical Artifact Description")
st.write("📝 Enter an artifact title or 📷 upload an image to generate rich historical descriptions 🏺, fascinating facts 📜, and engaging insights ✨")

def input_image_setup(uploaded_file):
    if uploaded_file is not None:
        bytes_data = uploaded_file.getvalue()
        return {
            "mime_type": uploaded_file.type,
            "data": bytes_data
        }
    return None

def extract_text(resp):
    if hasattr(resp, "text"):
        return resp.text
    return str(resp)

def build_fact_prompt(name):
    return (
        f"Provide one compelling and verifiable historical fact about '{name}'. "
        "Start with a museum-style hook sentence, then add 1-2 context sentences. "
        "If unsure, clearly say unknown instead of inventing."
    )

def build_main_prompt(name, word_count, has_image):
    visual_note = ""
    if has_image:
        visual_note = (
            "If an image is provided, describe visible materials, condition, "
            "and clearly mention when you are inferring."
        )

    return f"""
Write a detailed {word_count}-word historical description about "{name}".

Structure:
1) Title (1 line)
2) TL;DR (30-40 words)
3) Full Description covering:
   - Historical background
   - Cultural significance
   - Discovery details
   - Artistic importance
   - Impact or legacy
4) Materials & Technique: {visual_note}
5) Museum Label (50 words)
6) Social Media Caption (<=280 characters)
7) SEO Title + Meta Description
8) Suggested Tags (comma-separated)

Tone: vivid, accurate, authoritative.
If uncertain, say 'unknown'.
"""

artifact_name = st.text_input("Enter Artifact Name (Optional)")

word_count = st.number_input(
    "Enter Desired Word Count",
    min_value=200,
    max_value=2000,
    step=100
)

uploaded_file = st.file_uploader(
    "Upload Artifact Image (Optional)",
    type=["jpg", "jpeg", "png"]
)

if uploaded_file is not None:
    try:
        uploaded_file.seek(0)
        img_preview = Image.open(uploaded_file)
        st.image(img_preview, caption="Uploaded Image", width="stretch")
    except:
        pass

generate_button = st.button("Generate Artifact Description")

if generate_button:

    if artifact_name.strip() == "" and uploaded_file is None:
        st.warning("Please enter an artifact name or upload an image.")
    
    elif model is None:
        st.error("API key not configured. Set GOOGLE_API_KEY.")
    
    else:
        try:
            with st.spinner("Generating description..."):
                time.sleep(1)

                image_data = input_image_setup(uploaded_file)

                if artifact_name.strip() == "" and image_data is not None:
                    title_prompt = "Identify the historical artifact in this image and provide a suitable title."
                    title_response = model.generate_content([title_prompt, image_data])
                    artifact_name = extract_text(title_response)

                    st.subheader("📝 Generated Title")
                    st.write(artifact_name)

                fact_prompt = build_fact_prompt(
                    artifact_name if artifact_name.strip() else "the object shown in the image"
                )

                if image_data is not None:
                    fact_response = model.generate_content([fact_prompt, image_data])
                else:
                    fact_response = model.generate_content(fact_prompt)

                st.info("📜 Did You Know?")
                st.write(extract_text(fact_response))

                main_prompt = build_main_prompt(
                    artifact_name,
                    int(word_count),
                    image_data is not None
                )

                if image_data is not None:
                    response = model.generate_content([main_prompt, image_data])
                else:
                    response = model.generate_content(main_prompt)

                st.write(extract_text(response))

                if uploaded_file is None and artifact_name.strip() != "":
                    st.subheader("🖼️ AI Visual Concepts")

                    for i in range(3):
                        image_prompt = f"Describe a realistic artistic visualization of {artifact_name} in museum lighting, highly detailed."
                        image_result = model.generate_content(image_prompt)

                        st.markdown(f"**Concept {i+1}:**")
                        st.write(extract_text(image_result))

                st.markdown("---")
                st.success("✅ Description Generated Successfully!")

        except Exception as e:
            st.error(f"Error occurred: {e}")
