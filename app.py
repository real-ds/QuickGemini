import streamlit as st
import google.generativeai as genai
import re

# ----------------------------
# Page Config
# ----------------------------
st.set_page_config(
    page_title="QuickGemini Chat",
    page_icon="✨",
    layout="centered"
)

st.title("✨ QuickGemini")
st.caption("Chat with Gemini • Streamlit UI")

# ----------------------------
# Session State Init
# ----------------------------
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "model" not in st.session_state:
    st.session_state.model = None

# ----------------------------
# Sidebar: API Key
# ----------------------------
with st.sidebar:
    st.header("🔑 Gemini API Key")
    api_key = st.text_input(
        "Enter your Gemini API Key",
        type="password"
    )

    st.markdown("---")
    st.caption("API key is stored only for this session.")

# ----------------------------
# Preprocess Gemini Output
# ----------------------------
def preprocess_response(text):
    """
    Splits normal text and code blocks
    """
    pattern = r"```(\w+)?\n([\s\S]*?)```"
    parts = []
    last_index = 0

    for match in re.finditer(pattern, text):
        start, end = match.span()

        if start > last_index:
            parts.append(("text", text[last_index:start], None))

        language = match.group(1) or "text"
        code = match.group(2)
        parts.append(("code", code, language))

        last_index = end

    if last_index < len(text):
        parts.append(("text", text[last_index:], None))

    return parts

# ----------------------------
# Gemini Init
# ----------------------------
if api_key and st.session_state.model is None:
    try:
        genai.configure(api_key=api_key)
        st.session_state.model = genai.GenerativeModel("gemini-2.5-flash")
        st.success("Gemini connected successfully")
    except Exception as e:
        st.error(f"Failed to connect Gemini: {e}")
        st.stop()

if not api_key:
    st.info("👈 Enter your Gemini API key to start chatting.")
    st.stop()

# ----------------------------
# Render Chat History
# ----------------------------
for message in st.session_state.chat_history:
    with st.chat_message(message["role"]):
        if message["role"] == "assistant":
            blocks = preprocess_response(message["content"])
            for block_type, content, lang in blocks:
                if block_type == "text":
                    st.markdown(content)
                else:
                    st.code(content, language=lang)
        else:
            st.markdown(message["content"])

# ----------------------------
# Chat Input
# ----------------------------
user_prompt = st.chat_input("Ask Gemini something...")

if user_prompt:
    # User message
    st.session_state.chat_history.append({
        "role": "user",
        "content": user_prompt
    })

    with st.chat_message("user"):
        st.markdown(user_prompt)

    # Gemini response
    with st.chat_message("assistant"):
        with st.spinner("Gemini is thinking..."):
            try:
                response = st.session_state.model.generate_content(
                    user_prompt
                )
                reply = response.text
            except Exception as e:
                reply = f"❌ Error: {e}"

        blocks = preprocess_response(reply)
        for block_type, content, lang in blocks:
            if block_type == "text":
                st.markdown(content)
            else:
                st.code(content, language=lang)

    st.session_state.chat_history.append({
        "role": "assistant",
        "content": reply
    })
