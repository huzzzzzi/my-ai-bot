import streamlit as st
from google import genai
from google.genai import types
from PIL import Image

# --- PAGE CONFIGURATION ---
st.set_page_config(page_title="My Vision AI", page_icon="👁️", layout="wide")

# --- SIDEBAR SETTINGS ---
with st.sidebar:
    st.header("🤖 Bot Settings")
    
    # 1. Image Uploader
    uploaded_file = st.file_uploader("Upload an image (optional):", type=["jpg", "png", "jpeg"])
    
    # 2. Personality Control
    system_instruction = st.text_area(
        "Personality:",
        value="You are a helpful AI. If I show you an image, describe it in detail."
    )
    
    # 3. Clear Chat Button
    if st.button("Clear Chat", type="primary"):
        st.session_state.messages = []
        st.rerun()

# --- MAIN PAGE ---
st.title("👁️ My Vision AI")
st.caption("I can see! Upload an image in the sidebar.")

# OLD WAY: client = genai.Client(api_key="AIza...") <--- DELETE THIS

# NEW SECURE WAY:
# This looks for the key in the cloud's safe, not in the file.
if "GOOGLE_API_KEY" in st.secrets:
    my_key = st.secrets["GOOGLE_API_KEY"]
else:
    # This allows it to still run on your laptop if you have a secrets file, 
    # but for now, we are prepping for the cloud.
    st.error("Missing API Key! Set it in Streamlit Secrets.")
    st.stop()

client = genai.Client(api_key=my_key)

# --- SESSION STATE ---
if "messages" not in st.session_state:
    st.session_state.messages = []

# --- DISPLAY HISTORY ---
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        # If there was an image in this message, we could display it, 
        # but for simplicity, we just show text history.

# --- CHAT LOGIC ---
if prompt := st.chat_input("Ask something about the image..."):
    
    # 1. Display User Message
    with st.chat_message("user"):
        st.markdown(prompt)
        if uploaded_file:
            st.image(uploaded_file, caption="You uploaded this image", width=200)
    
    st.session_state.messages.append({"role": "user", "content": prompt})

    # 2. Prepare the Input for Gemini
    # We need to bundle the Text + Image together
    content_parts = [types.Part.from_text(text=prompt)]
    
    if uploaded_file:
        # Convert the uploaded file to a format Gemini understands
        image = Image.open(uploaded_file)
        content_parts.append(types.Part.from_image(image))

    # 3. Generate Response
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        
        try:
            # We use gemini-1.5-flash because it is Vision-capable AND Free
            response = client.models.generate_content(
                model="gemini-1.5-flash",
                contents=[types.Content(role="user", parts=content_parts)],
                config=types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    temperature=0.7
                )
            )
            
            full_response = response.text
            message_placeholder.markdown(full_response)
            st.session_state.messages.append({"role": "assistant", "content": full_response})
            
        except Exception as e:
            st.error(f"Error: {e}")