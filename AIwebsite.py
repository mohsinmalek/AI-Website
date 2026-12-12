import streamlit as st
from google import genai

st.set_page_config(
    page_title="AI Assistant",
    page_icon="🤖",
    layout="centered",
)

st.title("🤖 AI Assistant")
st.write("Welcome! Ask me anything and get AI powered answers.")

api_key = st.sidebar.text_input("Enter your API key:", type="password")

# 1. History ke liye list banao (sirf pehli baar)
if "messages" not in st.session_state:
    st.session_state.messages = []

# 2. Purane messages dikhao
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

# 3. Naya question lo
question = st.chat_input("Ask me anything...")

if question:
    st.session_state.messages.append({"role": "user", "content": question})

    if api_key:
        try:
            client = genai.Client(api_key=api_key)
            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=question,
            )
            answer = response.text
        except Exception as e:
            answer = f"Error: {e}"
    else:
        answer = "Please enter your Gemini API key in the sidebar."

    st.session_state.messages.append({"role": "assistant", "content": answer})
    st.rerun()