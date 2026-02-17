import streamlit as st
import os
from backend.rag_engine_ollama import generate_response
from backend.vector_store_local import add_documents_to_store, get_vector_store, delete_document_by_source
from backend.processor import process_documents
from backend.chat_history import init_chat_db, authenticate_user, register_user, save_message, get_chat_history, clear_chat_history
import uuid

# Initialize DB
init_chat_db()

st.set_page_config(page_title="SmartHR Portal", layout="wide", initial_sidebar_state="expanded")

# --- PREMIUM AESTHETIC DESIGN SYSTEM ---
st.markdown("""
<style>
    /* Import Premium Font */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    /* Global Reset & Typography */
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
        color: #1f2937;
        background-color: #f9fafb;
    }

    /* --- LOGIN SCREEN STYLING --- */
    .login-container {
        background: rgba(255, 255, 255, 0.95);
        padding: 3rem;
        border-radius: 16px;
        box-shadow: 0 10px 25px rgba(0, 0, 0, 0.05);
        max-width: 420px;
        margin: auto;
        border: 1px solid rgba(255, 255, 255, 0.2);
        backdrop-filter: blur(10px);
    }
    
    /* --- SIDEBAR STYLING --- */
    [data-testid="stSidebar"] {
        background-color: #ffffff;
        border-right: 1px solid #e5e7eb;
    }
    
    [data-testid="stSidebar"] h1 {
        color: #111827;
        font-weight: 700;
        letter-spacing: -0.5px;
    }

    /* --- CHAT INTERFACE --- */
    /* Assistant Message Bubble */
    [data-testid="stChatMessage"] {
        background-color: #ffffff;
        border: 1px solid #f3f4f6;
        border-radius: 12px;
        padding: 1.5rem;
        box-shadow: 0 2px 5px rgba(0,0,0,0.02);
        margin-bottom: 1rem;
    }

    /* User Message Bubble (Blue Theme) */
    [data-testid="stChatMessage"]:nth-child(odd) {
        background: linear-gradient(135deg, #eff6ff 0%, #dbeafe 100%);
        border: 1px solid #bfdbfe;
    }
    
    /* Avatar Styling */
    .stChatMessage .stChatMessageAvatar {
        background-color: #3b82f6;
        color: white;
        border-radius: 50%;
    }

    /* --- INPUT FIELDS --- */
    .stTextInput input {
        border-radius: 8px;
        border: 1px solid #e5e7eb;
        padding: 0.75rem 1rem;
        transition: all 0.2s ease;
    }
    
    .stTextInput input:focus {
        border-color: #3b82f6;
        box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
    }

    /* --- BUTTONS --- */
    .stButton button {
        background: linear-gradient(to right, #2563eb, #3b82f6);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.6rem 1.5rem;
        font-weight: 600;
        letter-spacing: 0.3px;
        transition: all 0.2s ease;
        box-shadow: 0 4px 6px rgba(37, 99, 235, 0.2);
    }
    
    .stButton button:hover {
        transform: translateY(-1px);
        box-shadow: 0 6px 12px rgba(37, 99, 235, 0.3);
    }
    
    .stButton button:active {
        transform: translateY(0);
    }

    /* --- TABS --- */
    .stTabs [data-baseweb="tab-list"] {
        gap: 24px;
        border-bottom: 1px solid #e5e7eb;
    }

    .stTabs [data-baseweb="tab"] {
        height: 50px;
        white-space: pre-wrap;
        background-color: transparent;
        border-radius: 4px 4px 0 0;
        gap: 1px;
        padding-top: 10px;
        padding-bottom: 10px;
        color: #6b7280;
        font-weight: 500;
    }

    .stTabs [aria-selected="true"] {
        background-color: transparent;
        color: #2563eb;
        border-bottom: 2px solid #2563eb;
    }

    /* Hide Streamlit Branding but KEEP Header for Sidebar Toggle */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    
    /* Make header transparent but clickable */
    header[data-testid="stHeader"] {
        background: transparent;
    }
    
    /* Hide the 'Deploy' button specifically if possible, or just keep header clean */
    .stDeployButton {
        display: none;
    }
</style>
""", unsafe_allow_html=True)

# --- SESSION STATE INITIALIZATION ---
if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())
if "user" not in st.session_state:
    st.session_state.user = None

# --- LOGIN SCREEN ---
if not st.session_state.user:
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown("<br><br>", unsafe_allow_html=True)
        st.title("SmartHR Portal")
        st.markdown("Please sign in or create an account to access the employee portal.")
        
        login_tab, signup_tab = st.tabs(["Sign In", "Sign Up"])
        
        with login_tab:
            with st.form("login_form"):
                username = st.text_input("Username")
                password = st.text_input("Password", type="password")
                submit = st.form_submit_button("Sign In")
                
                if submit:
                    full_name = authenticate_user(username, password)
                    if full_name:
                        st.session_state.user = {"username": username, "name": full_name}
                        st.rerun()
                    else:
                        st.error("Invalid credentials. Please try again.")
        
        with signup_tab:
            with st.form("signup_form"):
                new_username = st.text_input("Choose Username")
                new_fullname = st.text_input("Full Name")
                new_password = st.text_input("Choose Password", type="password")
                confirm_password = st.text_input("Confirm Password", type="password")
                submit_signup = st.form_submit_button("Create Account")
                
                if submit_signup:
                    if new_password != confirm_password:
                        st.error("Passwords do not match!")
                    elif not new_username or not new_password or not new_fullname:
                        st.error("All fields are required!")
                    else:
                        success, message = register_user(new_username, new_password, new_fullname)
                        if success:
                            st.success("Account created successfully! Please switch to 'Sign In' tab to login.")
                        else:
                            st.error(f"Registration failed: {message}")

    st.stop()

# --- MAIN APP (LOGGED IN) ---

# Sidebar
with st.sidebar:
    st.title("SmartHR")
    st.markdown(f"**User:** {st.session_state.user['name']}")
    st.markdown("---")
    
    st.subheader("System Settings")
    
    # Add Agent Mode Toggle
    use_agent = st.checkbox(
        "Enable Agent Mode (Tools)",
        value=False,
        help="Agent mode allows the AI to use tools like calculating dates, checking balances, and drafting emails"
    )
    
    if use_agent:
        st.info("Agent Mode: AI can use tools to perform actions")
    else:
        st.info("Standard Mode: Basic question answering")
    
    selected_model = st.selectbox(
        "AI Model", 
        ["llama3.2:1b", "llama3.2", "mistral", "phi3", "llava"],
        index=0,
        help="llama3.2:1b: Lowest RAM | llama3.2: Standard | mistral: Smartest"
    )
    temperature = st.slider("Response Creativity", 0.0, 1.0, 0.3)
    
    st.markdown("---")
    st.subheader("System Status")
    
    # Ollama Status Check
    try:
        import requests
        # Use environment variable for Docker, fallback to localhost for local runs
        ollama_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        response = requests.get(f"{ollama_url}/api/tags", timeout=2)
        if response.status_code == 200:
            st.markdown('<span style="color:#10b981; font-weight:bold">●</span> System Online', unsafe_allow_html=True)
    except:
        st.markdown('<span style="color:#ef4444; font-weight:bold">●</span> System Offline', unsafe_allow_html=True)

    st.markdown("---")
    col_a, col_b = st.columns(2)
    with col_a:
        if st.button("Clear Chat"):
            clear_chat_history(st.session_state.session_id)
            st.rerun()
    with col_b:
        if st.button("Sign Out"):
            st.session_state.user = None
            st.rerun()

# Main Content Area
tab1, tab2 = st.tabs(["Employee Assistance", "Administration"])

# --- CHAT TAB ---
with tab1:
    st.header("Employee Assistance")
    st.markdown("Ask questions regarding company policies, benefits, and procedures.")
    
    # Container for chat history
    chat_container = st.container()
    
    # Load History from DB
    history = get_chat_history(st.session_state.session_id)
    
    with chat_container:
        for msg in history:
            role_label = "Assistant" if msg["role"] == "assistant" else st.session_state.user['name']
            avatar = None # Default avatars
            
            with st.chat_message(msg["role"], avatar=avatar):
                st.markdown(f"**{role_label}**")
                st.markdown(msg["content"])
            
    # User Input
    if prompt := st.chat_input("Type your question here..."):
        # 1. Display User Message
        with st.chat_message("user"):
            st.markdown(f"**{st.session_state.user['name']}**")
            st.markdown(prompt)
        save_message(st.session_state.session_id, "user", prompt)
        
        # 2. Format History for RAG (Limit to last 3 turns to prevent hallucination)
        recent_history = history[-3:] if len(history) > 3 else history
        history_str = "\n".join([f"{m['role'].title()}: {m['content']}" for m in recent_history])
        
        # 3. Generate Response
        with st.chat_message("assistant"):
            st.markdown("**Assistant**")
            with st.spinner("Processing inquiry..."):
                # Choose response engine based on mode
                if use_agent:
                    from backend.agent_engine import generate_agent_response
                    # Inject employee context into the query
                    employee_id = st.session_state.user['username']
                    contextual_query = f"[Employee ID: {employee_id}] {prompt}"
                    
                    response_data = generate_agent_response(
                        contextual_query,
                        chat_history=history_str,
                        model_name=selected_model,
                        temperature=temperature
                    )
                else:
                    response_data = generate_response(
                        prompt, 
                        chat_history=history_str,
                        model_name=selected_model, 
                        temperature=temperature
                    )
                    
                response = response_data["result"]
                st.markdown(response)
                
                # Show sources (only in RAG mode)
                if not use_agent and response_data.get("source_documents"):
                    with st.expander("Reference Documents"):
                        for doc in response_data["source_documents"]:
                            source_name = os.path.basename(doc.metadata.get('source', 'Unknown Document'))
                            page_num = doc.metadata.get('page', 'N/A')
                            st.markdown(f"**Source:** {source_name} (Page {page_num})")
                            st.caption(doc.page_content[:300] + "...")
                        
        save_message(st.session_state.session_id, "assistant", response)

# --- ADMIN TAB ---
with tab2:
    st.header("Knowledge Base Administration")
    st.markdown("Upload and manage policy documents to update the AI knowledge base.")
    
    # --- UPLOAD SECTION ---
    st.subheader("Upload New Documents")
    with st.form("upload_form"):
        uploaded_files = st.file_uploader("Select Documents (PDF, DOCX, TXT)", accept_multiple_files=True)
        submit_upload = st.form_submit_button("Process and Update Database")
        
        if submit_upload and uploaded_files:
            with st.spinner("Ingesting documents..."):
                # Save files temporarily
                temp_paths = []
                if not os.path.exists("data/uploads"):
                    os.makedirs("data/uploads")
                    
                for uploaded_file in uploaded_files:
                    file_path = os.path.join("data/uploads", uploaded_file.name)
                    with open(file_path, "wb") as f:
                        f.write(uploaded_file.getbuffer())
                    temp_paths.append(file_path)
                
                # Process
                docs = process_documents(temp_paths)
                add_documents_to_store(docs)
                st.success(f"Successfully indexed {len(docs)} document segments.")
                st.rerun()

    st.markdown("---")
    
    # --- MANAGE DOCUMENTS SECTION ---
    st.subheader("Manage Documents")
    
    if not os.path.exists("data/uploads"):
        os.makedirs("data/uploads")
        
    files = os.listdir("data/uploads")
    
    if not files:
        st.info("No documents uploaded yet.")
    else:
        for file in files:
            col1, col2 = st.columns([4, 1])
            with col1:
                st.markdown(f"📄 **{file}**")
            with col2:
                if st.button("Delete", key=f"del_{file}"):
                    file_path = os.path.join("data/uploads", file)
                    
                    # 1. Delete from Vector Store
                    abs_path = os.path.abspath(file_path)
                    delete_document_by_source(abs_path)
                    
                    # 2. Delete from Disk
                    try:
                        os.remove(file_path)
                        st.success(f"Deleted {file}")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error deleting file: {e}")
