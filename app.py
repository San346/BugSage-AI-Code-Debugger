import streamlit as st
import os
import shutil
import openai

# ----------------------- PAGE SETUP -----------------------
st.set_page_config(
    page_title="🐍 BugSage - AI Bug Fix Generator",
    layout="wide",
    page_icon="🧠",
    initial_sidebar_state="expanded"
)

# ----------------------- SIDEBAR --------------------------
st.sidebar.markdown(
    """
    <h2 style='color:#FFD700;'>⚙️ BugSage Settings</h2>
    """,
    unsafe_allow_html=True
)
model_choice = st.sidebar.radio(
    "Choose Model:",
    ["🪄 OpenAI (Cloud)", "💻 Local HF (Offline)"]
)
st.sidebar.markdown(
    "<hr><p style='color:#888;'>💡 Select the backend for AI bug fixing</p>",
    unsafe_allow_html=True
)

# ----------------------- MAIN TITLE -----------------------
st.markdown(
    """
    <h1 style='text-align:center; color:#6A5ACD; font-family:Trebuchet MS;'>🐍 BugSage</h1>
    <h4 style='text-align:center; color:#555;'>AI-powered Bug Fix Generator for Python Developers</h4>
    """,
    unsafe_allow_html=True
)
st.markdown("---")

# ----------------------- FILE UPLOAD SECTION -----------------------
st.markdown(
    "<h3 style='color:#32CD32;'>📂 Upload Your Buggy Python Files</h3>",
    unsafe_allow_html=True
)
uploaded_files = st.file_uploader(
    "Upload one or more Python files (.py):", type=["py"], accept_multiple_files=True
)

output_dir = os.path.join(os.getcwd(), "fixed_files")
if not os.path.exists(output_dir):
    os.makedirs(output_dir)

# ----------------------- FILE PROCESSING -----------------------
if st.button("🚀 Run Bug Fix Generator"):
    if uploaded_files:
        st.success("✨ Processing started... Please wait while the magic happens!")
        for uploaded_file in uploaded_files:
            file_content = uploaded_file.read().decode("utf-8")

            # Simulated fix logic
            fixed_code = file_content.replace("pritn", "print").replace("def ", "def ")

            output_path = os.path.join(output_dir, uploaded_file.name)
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(fixed_code)

            st.markdown(
                f"""
                <div style='background-color:#f0f8ff; padding:10px; border-radius:10px; margin:10px 0;'>
                    ✅ <b style='color:#32CD32;'>Fixed and saved:</b> {uploaded_file.name}
                </div>
                """,
                unsafe_allow_html=True
            )

        st.markdown(
            f"""
            <div style='background-color:#d1ffd1; padding:15px; border-radius:10px; margin-top:20px;'>
                🎉 <b>All files processed successfully!</b><br>
                📁 Output saved in: <code>{output_dir}</code>
            </div>
            """,
            unsafe_allow_html=True
        )
    else:
        st.warning("⚠️ Please upload at least one Python file before running!")

# ----------------------- FOOTER -----------------------
st.markdown("---")
st.markdown(
    "<p style='text-align:center; color:gray;'>💡 Powered by OpenAI & Hugging Face | BugSage 2025</p>",
    unsafe_allow_html=True
)
