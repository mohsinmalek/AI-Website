import streamlit as st
import os
from google import genai

# Page Configuration
st.set_page_config(
    page_title="AI Assistant",
    page_icon="🤖",
    layout="wide"
)

# API Key - Hidden from users
try:
    API_KEY = st.secrets["GEMINI_API_KEY"]
except Exception:
    API_KEY = os.getenv("GEMINI_API_KEY", "")

if not API_KEY:
    st.error("AI Assistant is temporarily unavailable.")
    st.stop()

# Gemini Client
client = genai.Client(api_key=API_KEY)

MODEL = "gemini-3.5-flash-lite"

# Initialize Chat History
if "messages" not in st.session_state:
    st.session_state.messages = []

# Application Title
st.title("🤖 AI Assistant")
st.write("Welcome! Ask me anything and get AI powered answers.")

st.divider()

# Clear Chat Button
if st.button("🗑️ Clear Chat"):
    st.session_state.messages = []
    st.rerun()

# Display Previous Messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat Input
user_input = st.chat_input("Ask me anything...")

if user_input:

    # Display User Message
    st.session_state.messages.append({
        "role": "user",
        "content": user_input
    })

    with st.chat_message("user"):
        st.markdown(user_input)

    # Generate AI Response
    with st.chat_message("assistant"):

        with st.spinner("AI is thinking..."):

            try:
                conversation = ""

                for message in st.session_state.messages:
                    if message["role"] == "user":
                        conversation += f"User: {message['content']}\n"
                    else:
                        conversation += f"Assistant: {message['content']}\n"

                prompt = f"""
You are a helpful, intelligent AI assistant.

Instructions:
1. Answer clearly and accurately.
2. Use simple language when appropriate.
3. Be friendly and professional.
4. Remember the previous conversation.
5. Give detailed answers when necessary.

Conversation:
{conversation}

Assistant:
"""

                response = client.models.generate_content(
                    model=MODEL,
                    contents=prompt
                )

                answer = response.text

                if not answer:
                    answer = "I could not generate a response. Please try again."

                st.markdown(answer)

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer
                })

            except Exception:
                st.error(
                    "AI is temporarily unavailable. Please try again later."
                )
