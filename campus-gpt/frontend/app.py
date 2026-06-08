import streamlit as st
import requests

ADMIN_PASSWORD = "admin123"
STUDENT_PASSWORD = "student123"

# =========================
# CONFIG
# =========================
st.set_page_config(
    page_title="Campus GPT",
    page_icon="🎓",
    layout="wide"
)

BACKEND_URL = "http://127.0.0.1:8000"

# LOGIN SYSTEM
# =========================

if "role" not in st.session_state:
    st.session_state.role = None

if st.session_state.role is None:

    st.title("🎓 CampusGPT Login")

    role = st.selectbox(
        "Login As",
        ["Admin", "Student"]
    )

    password = st.text_input(
        "Password",
        type="password"
    )

    if st.button("Login", key="login_btn"):

        if role == "Admin" and password == ADMIN_PASSWORD:

            st.session_state.role = "Admin"
            st.rerun()

        elif role == "Student" and password == STUDENT_PASSWORD:

            st.session_state.role = "Student"
            st.rerun()

        else:

            st.error("Invalid Password")

    st.stop()
# =========================
BACKEND_URL = "http://127.0.0.1:8000"

# =========================
# SESSION STATE
# =========================
if "messages" not in st.session_state:
    st.session_state.messages = []

if "uploaded_files" not in st.session_state:
    st.session_state.uploaded_files = []

# =========================
# CUSTOM CSS
# =========================
st.markdown("""
<style>
.main { padding-top: 1rem; }

.stApp {
    background-color: #0b1020;
}

h1,h2,h3,h4,p,label {
    color: white !important;
}

section[data-testid="stSidebar"] {
    background-color: #111827;
}
[data-testid="stFileUploader"]{
    width:100% !important;
}

[data-testid="stFileUploaderDropzone"]{
    min-height:350px !important;
    padding:30px !important;
    border-radius:20px !important;
    border:2px dashed #7c3aed !important;
}
.stButton > button {
    width: 100%;
    border-radius: 10px;
    border: none;
    background: linear-gradient(90deg,#7c3aed,#2563eb);
    color: white;
    font-weight: bold;
    padding: 10px;
}

.chat-question {
    background: #1f2937;
    padding: 12px;
    border-radius: 10px;
    margin-bottom: 8px;
}

.chat-answer {
    background: #065f46;
    padding: 12px;
    border-radius: 10px;
    margin-bottom: 15px;
}
</style>
""", unsafe_allow_html=True)

# =========================
# SIDEBAR
# =========================
with st.sidebar:
    st.success(
    f"🔒 Logged in as: {st.session_state.role}"
)

    if st.button("🚪 Logout", key="logout_btn"):
        st.session_state.role = None
        st.rerun()
    st.title("🤖 Campus GPT")


    if st.button("➕ New Chat"):
        st.session_state.messages = []
        st.rerun()

    if st.button("🗑️ Clear Chat"):
        st.session_state.messages = []
        st.session_state.uploaded_files = []
        st.rerun()

    st.markdown("---")

    uploaded_files = None

if st.session_state.role == "Admin":

    uploaded_files = st.file_uploader(
        "📄 Upload PDF Files",
        type=["pdf"],
        accept_multiple_files=True
    )

else:

    st.info(
        "📚 Student Mode: PDF Upload Disabled"
    )

    st.markdown("---")

    st.subheader("📊 Statistics")
    st.metric("Questions Asked", len(st.session_state.messages))
    st.metric("Uploaded PDFs", len(st.session_state.uploaded_files))

    st.markdown("---")

    if st.session_state.uploaded_files:
        st.subheader("📚 Uploaded Files")
        for file in st.session_state.uploaded_files:
            st.write(f"✅ {file}")

# =========================
# HEADER
# =========================
st.title("🎓 Campus GPT")
st.markdown("### AI Powered College Document Assistant")

# =========================
# PDF UPLOAD HANDLER
# =========================
if (
    st.session_state.role == "Admin"
    and uploaded_files
):
    for uploaded_file in uploaded_files:

        if uploaded_file.name not in st.session_state.uploaded_files:

            files = {
                "file": (
                    uploaded_file.name,
                    uploaded_file.getvalue(),
                    uploaded_file.type
                )
            }

            try:
                with st.spinner(f"Processing {uploaded_file.name}..."):

                    response = requests.post(
                        f"{BACKEND_URL}/upload",
                        files=files
                    )

                if response.status_code == 200:
                    st.session_state.uploaded_files.append(uploaded_file.name)
                    st.success(f"✅ {uploaded_file.name} uploaded successfully")

                else:
                    st.error(f"❌ Upload failed: {uploaded_file.name}")
                    try:
                        st.error(response.json())
                    except:
                        st.error(response.text)

            except Exception as e:
                st.error(f"❌ Backend Server Not Running or Error: {e}")

# =========================
# SHOW UPLOADED FILES
# =========================
if st.session_state.uploaded_files:
    st.subheader("📚 Uploaded Documents")

    for file_name in st.session_state.uploaded_files:
        st.write(f"✅ {file_name}")

# =========================
# ASK QUESTION
# =========================
query = st.text_input("Ask a question from uploaded PDFs")

col1, col2 = st.columns(2)

with col1:
    ask_btn = st.button("🚀 Ask Question")

with col2:
    clear_btn = st.button("🧹 Clear Input")

if clear_btn:
    st.rerun()

# =========================
# QUERY HANDLER
# =========================
if ask_btn:

    if not query.strip():
        st.warning("Please enter a question.")

    else:
        try:
            with st.spinner("Generating answer..."):

                response = requests.get(
                    f"{BACKEND_URL}/query",
                    params={"question": query}
                )

            if response.status_code == 200:
                data = response.json()
                answer = data.get("answer", "No answer found.")

                st.subheader("🤖 Answer")
                st.success(answer)
                st.download_button(
    label="📥 Download Answer",
    data=answer,
    file_name="campusgpt_answer.txt",
    mime="text/plain"
)

                st.session_state.messages.append({
                    "question": query,
                    "answer": answer
                })

            else:
                st.error(f"Server Error: {response.status_code}")

        except Exception as e:
            st.error(f"Error: {e}")

# =========================
# CHAT HISTORY
# =========================
st.markdown("---")
st.subheader("💬 Chat History")

if not st.session_state.messages:
    st.info("No conversations yet.")

else:
    for msg in reversed(st.session_state.messages):

        st.markdown(f"""
        <div class='chat-question'>
        🧑 <b>Question:</b><br>
        {msg['question']}
        </div>
        """, unsafe_allow_html=True)

        st.markdown(f"""
        <div class='chat-answer'>
        🤖 <b>Answer:</b><br>
        {msg['answer']}
        </div>
        """, unsafe_allow_html=True)