import streamlit as st
import ollama

# Set page config
st.set_page_config(page_title="Ollama Chatbot", page_icon="🤖", layout="centered")

# Custom CSS for a clean, premium look
st.markdown("""
<style>
    .main {
        background-color: #ffffff;
    }
    .stChatMessage {
        border-radius: 12px;
        padding: 1rem;
        margin-bottom: 0.5rem;
    }
    .stChatInputContainer {
        padding-bottom: 2rem;
    }
    h1 {
        color: #1a1a1a;
        font-family: 'Inter', sans-serif;
        text-align: center;
        font-size: 2rem;
        margin-bottom: 1rem;
    }
    div[data-testid="column"] {
        display: flex;
        align-items: center;
    }
    hr {
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

st.title("🤖 Ollama Chatbot")

# Initialize session state for chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Model fetching with better error handling
def get_models():
    try:
        response = ollama.list()
        # Handle both old and new API structures
        if isinstance(response, dict) and 'models' in response:
            models = response['models']
        elif hasattr(response, 'models'):
            models = response.models
        else:
            models = []
            
        names = []
        for m in models:
            if isinstance(m, dict):
                names.append(m.get('name') or m.get('model'))
            elif hasattr(m, 'model'):
                names.append(m.model)
            elif hasattr(m, 'name'):
                names.append(m.name)
        
        return [n for n in names if n]
    except:
        return []

model_list = get_models()
default_models = ["llama3", "mistral"]
available_models = model_list if model_list else default_models

# Header UI: Model Selection and Clear Chat
col1, col2 = st.columns([4, 1])

with col1:
    selected_model = st.selectbox(
        "Model",
        available_models,
        label_visibility="collapsed",
        index=0
    )

with col2:
    if st.button("Clear History", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

st.markdown("---")

# Display chat messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# User input
if prompt := st.chat_input("Ask me anything..."):
    st.chat_message("user").markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        full_response = ""
        
        try:
            response = ollama.chat(
                model=selected_model,
                messages=st.session_state.messages,
                stream=True,
            )
            
            for chunk in response:
                content = chunk.get('message', {}).get('content', '')
                full_response += content
                message_placeholder.markdown(full_response + "▌")
            
            message_placeholder.markdown(full_response)
        except Exception as e:
            st.error("Connection to Ollama failed. Please ensure the service is running.")
            full_response = "I couldn't reach the Ollama service. Make sure it's running locally."
            message_placeholder.markdown(full_response)

    st.session_state.messages.append({"role": "assistant", "content": full_response})
