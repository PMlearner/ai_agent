import streamlit as st
import requests
import os
from typing import List, Dict, Any
from dotenv import load_dotenv
load_dotenv()
# Set page config
st.set_page_config(
    page_title="Document Chatbot", 
    layout="wide",
    initial_sidebar_state="expanded"
)

# Backend URLs
BACKEND_BASE_URL = os.getenv("BACKEND_URL")
UPLOAD_URL = f"{BACKEND_BASE_URL}/upload"
DELETE_URL = f"{BACKEND_BASE_URL}/delete"
FETCH_FILES_URL = f"{BACKEND_BASE_URL}/fetch_files"
ASK_URL = f"{BACKEND_BASE_URL}/ask"

# Initialize session states
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "uploaded_files" not in st.session_state:
    st.session_state.uploaded_files = []
if "selected_file" not in st.session_state:
    st.session_state.selected_file = None
if "agent_selector" not in st.session_state:
    st.session_state.agent_selector = []

def fetch_uploaded_files():
    """Fetch list of uploaded files from backend"""
    try:
        response = requests.get(FETCH_FILES_URL)
        if response.status_code == 200:
            files = response.json().get("files", [])
            st.session_state.uploaded_files = files
            return files
        else:
            st.error("Failed to fetch files")
            return []
    except Exception as e:
        st.error(f"Error fetching files: {str(e)}")
        return []

def upload_file(file):
    """Upload file to backend"""
    try:
        files = {"file": (file.name, file, file.type)}
        response = requests.post(UPLOAD_URL, files=files)
        
        if response.status_code == 200:
            message = response.json().get("message", "File uploaded successfully")
            st.success(f"✅ {message}")
            # Clear chat history and add welcome message
            if not st.session_state.chat_history:
                st.session_state.chat_history.append({
                    "type": "ai",
                    "message": f"👋 Hi! {message} You can ask questions about it."
                })
            # Refresh file list
            # fetch_uploaded_files()
            return True
        else:
            st.error(f"❌ Upload failed: {response.text}")
            return False
    except Exception as e:
        st.error(f"❌ Upload error: {str(e)}")
        return False

def delete_file(filename):
    """Delete file from backend"""
    try:
        response = requests.delete(f"{DELETE_URL}/{filename}")
        if response.status_code == 200:
            message = response.json().get("message", "File deleted successfully")
            st.success(f"FIle Deleted")

            return True
        else:
            st.error(f"❌ Delete failed: {response.text}")
            return False
        
    except Exception as e:
        st.error(f"❌ Delete error: {str(e)}")
        return False
    finally:
        fetch_uploaded_files()

def ask_question(question: str, agents: List[str]) -> Dict[str, str]:
    """Send question to selected agents and return their responses."""
    responses = {}
    payload = {"question": question}

    try:
        if "React Agent" in agents:
            response = requests.post(f"{BACKEND_BASE_URL}/ask", json=payload)
            if response.status_code == 200:
                responses["React Agent"] = response.json().get("answer", "No answer received")
            else:
                responses["React Agent"] = f"Error: {response.text}"

        if "Graph Agent" in agents:
            response = requests.post(f"{BACKEND_BASE_URL}/ask_graph", json=payload)
            if response.status_code == 200:
                responses["Graph Agent"] = response.json().get("answer", "No answer received")
            else:
                responses["Graph Agent"] = f"Error: {response.text}"

    except Exception as e:
        responses["Error"] = str(e)

    return responses


# Sidebar for file management
with st.sidebar:
    st.header("📁 File Management")
    
    # File upload section
    st.subheader("Upload New File")
    uploaded_file = st.file_uploader(
        "Choose a file", 
        type=["txt", "pdf", "docx", "md"],
        key="file_uploader"
    )
    
    if uploaded_file and st.button("📤 Upload File", key="upload_btn"):
        with st.spinner("Uploading file..."):
            upload_file(uploaded_file)
    
    st.divider()
    
    st.subheader("🤖 Select Agent(s)")
    selected_agents = st.multiselect(
        "Choose agents to query:",
        options=["React Agent", "Graph Agent"],
        default=["React Agent"],
        key="agent_selector_new"
    )
        

    fetch_uploaded_files()
    
    if st.session_state.uploaded_files:
        st.subheader("📋 Uploaded Files")
        
        for filename in st.session_state.uploaded_files:
            col1, col2 = st.columns([3, 1])
            
            with col1:
                if st.button(f"📄 {filename}", key=f"select_{filename}"):
                    st.session_state.selected_file = filename
                # if st.session_state.selected_file:
                #     if st.button("🗑️", key=f"delete_{st.session_state.selected_file}", help=f"Delete {st.session_state.selected_file}"):
                #         delete_file(st.session_state.selected_file)
                #         st.session_state.selected_file=None

            
            with col2:
                if st.session_state.selected_file:
                    if st.button("🗑️", key=f"delete_{st.session_state.selected_file}", help=f"Delete {st.session_state.selected_file}"):
                        delete_file(st.session_state.selected_file)
                        st.session_state.selected_file=None
                        st.rerun()



# Main chat area
st.title("🤖 Document Chatbot")



# Chat history display
chat_container = st.container()
with chat_container:
    for chat in st.session_state.chat_history:
        if chat["type"] == "user":
            st.markdown(
                f"""
                <div style='background-color: #DCF8C6; color: #000000; padding: 10px 15px; 
                            border-radius: 15px; margin: 10px 0; max-width: 80%; 
                            margin-left: auto; text-align: right;'>
                    <strong>🧑 You:</strong><br>{chat["message"]}
                </div>
                """,
                unsafe_allow_html=True
            )

        elif chat["type"] == "ai":
            if isinstance(chat["message"], dict):
                agents = list(chat["message"].keys())
                col1, col2 = st.columns(2)
                if len(agents) == 1:
                    with col1:
                        st.markdown(f"**🤖 {agents[0]}**")
                        st.markdown(chat["message"][agents[0]])
                elif len(agents) >= 2:
                    with col1:
                        st.markdown(f"**🤖 {agents[0]}**")
                        st.markdown(chat["message"][agents[0]])

                    with col2:
                        st.markdown(f"**🤖 {agents[1]}**")
                        st.markdown(chat["message"][agents[1]])
            else:
                st.markdown(
                    f"""
                    <div style='background-color: #F0F0F0; color: #000000; padding: 10px 15px; 
                                border-radius: 15px; margin: 10px 0; max-width: 80%;'>
                        <strong>🤖 Assistant:</strong><br>{chat["message"]}
                    </div>
                    """,
                    unsafe_allow_html=True
                )

        


user_question = st.chat_input("Type your question here...")

if user_question:
    st.session_state.pending_question = user_question
    st.session_state.agent_selector = selected_agents  # Save current selection
    st.session_state.chat_history.append({
        "type": "user",
        "message": user_question
    })
    st.rerun()

# Check if there's a pending question to answer
if "pending_question" in st.session_state:
    with st.spinner("🤔 Thinking..."):
        agent_responses = ask_question(st.session_state.pending_question, st.session_state.agent_selector)

    for agent, response in agent_responses.items():
        st.session_state.chat_history.append({
            "type": "ai",
            "message": f"<strong>{agent}:</strong><br>{response}"
        })

    del st.session_state.pending_question  # Clear it

    if len(st.session_state.chat_history) > 10:
        st.session_state.chat_history = st.session_state.chat_history[-10:]

    st.rerun()


# Auto-fetch files on first load


