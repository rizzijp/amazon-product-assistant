import streamlit as st
import requests
from chatbot_ui.core.config import config

# Function to make API calls with error handling
def api_call(method, url, **kwargs):

    # Function to show error message as a popup in the top-right corner
    def _show_error_popup(message):
        """Show error message as a popup in the top-right corner."""
        st.session_state["error_popup"] = {
            "visible": True,
            "message": message,
        }

    try:
        # Make the API call
        response = getattr(requests, method)(url, **kwargs)

        try:
            # Parse the response as JSON
            response_data = response.json()
        # If the response is not JSON, return an error message
        except requests.exceptions.JSONDecodeError:
            response_data = {"message": "Invalid response from the server."}
        
        # If the response is OK, return the response data
        if response.ok:
            return True, response_data
        
        # If the response is not OK, return the error message
        return False, response_data
    
    except requests.exceptions.ConnectionError:
        # Show error message if the connection fails
        _show_error_popup("Failed to connect to the server. Please check your connection and try again.")
        return False, {"message": "Connection error."}
    except requests.exceptions.Timeout:
        # Show error message if the request times out
        _show_error_popup("The request timed out. Please try again later.")
        return False, {"message": "Request timed out."}
    except Exception as e:
        # Show error message if an unexpected error occurs
        _show_error_popup(f"An unexpected error occurred: {str(e)}")
        return False, {"message": str(e)}

# Sidebar with a dropdown for the model list and providers
with st.sidebar:
    st.title("Settings")

    # Dropdown for model selection
    provider = st.selectbox(
        "Provider", 
        ["OpenAI", "Groq", "Google"],
    )
    if provider == "OpenAI":
        model_name = st.selectbox(
            "Model", 
            ["gpt-5-nano", "gpt-5", "gpt-5-mini"],
        )
    elif provider == "Groq":
        model_name = st.selectbox(
            "Model", 
            ["llama-3.3-70b-versatile"],
        )
    else:
        model_name = st.selectbox(
            "Model", 
            ["gemini-2.5-flash"]
        )

    # Save provider and model to session state
    st.session_state.provider = provider
    st.session_state.model_name = model_name

# Initialize the messages object in session state
if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "assistant", "content": "Hello! How can I assist you today?"}]

# Display chat messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat input
if prompt := st.chat_input("Hello! How can I assist you today?"):
    # Add the user's message to the messages list
    st.session_state.messages.append({"role": "user", "content": prompt})
    # Display the user's message
    with st.chat_message("user"):
        st.markdown(prompt)

    # Display the assistant's message
    with st.chat_message("assistant"):
        # Make the API call to the chat endpoint
        output = api_call("post", f"{config.API_URL}/chat", json={
            "provider": st.session_state.provider,
            "model_name": st.session_state.model_name,
            "messages": st.session_state.messages,
        })
        # If the API call is successful, get the response data
        response_data = output[1]
        # Get the answer from the response data
        answer = response_data["message"]
        # Display the answer
        st.write(answer)
    # Add the assistant's message to the messages list
    st.session_state.messages.append({"role": "assistant", "content": answer})