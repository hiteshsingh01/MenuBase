import streamlit as st
import os
from datetime import datetime

# Import all section functions
from Sections.Linux import linux_section
from Sections.Windows import windows_section
from Sections.Python import python_automation_section
from Sections.DevOps import devops_section
from Sections.Cloud import cloud_section
from Sections.Full_stack import full_stack_section
from Sections.Javascript import javascript_tasks_section

# Initialize session state for theme
if 'dark_mode' not in st.session_state:
    st.session_state.dark_mode = False

# -------------------- THEME & STYLING --------------------
def get_theme_css(dark_mode):
    if dark_mode:
        return """
        <style>
        /* Metallic Dark Theme */
        body, .stApp {
            background: linear-gradient(135deg, #0a0a0a 0%, #1a1a1a 25%, #0f0f0f 50%, #1a1a1a 75%, #0a0a0a 100%) !important;
            color: #E0E0E0 !important;
            font-family: 'Inter', 'Roboto', 'Helvetica Neue', sans-serif !important;
        }

        /* Text Styling */
        .stMarkdown, .stText, .stWrite, p, div, span, label {
            color: #E0E0E0 !important;
        }
        h1, h2, h3, h4, h5, h6 {
            color: #FFFFFF !important;
            font-weight: 700 !important;
            text-shadow: 0 0 10px rgba(255,255,255,0.1);
        }
        .section-header {
            font-size: 1.8rem;
            font-weight: bold;
            margin-bottom: 1rem;
            border-bottom: 2px solid #4A90E2;
            padding-bottom: 0.4rem;
            background: linear-gradient(90deg, #4A90E2, #357ABD);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }
        .main-header {
            font-size: 2.5rem;
            font-weight: 800;
            text-align: center;
            margin-bottom: 2rem;
            background: linear-gradient(135deg, #4A90E2, #357ABD, #2E5F8A);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            text-shadow: 0 0 20px rgba(74,144,226,0.3);
        }

        /* Sidebar */
        .sidebar .sidebar-content {
            background: linear-gradient(180deg, #0a0a0a 0%, #1a1a1a 100%) !important;
            border-right: 1px solid #333333;
        }
        .sidebar .sidebar-content * {
            color: #E0E0E0 !important;
        }

        /* Inputs */
        .stTextInput input, .stTextArea textarea, .stSelectbox div[data-baseweb="select"] > div {
            background: linear-gradient(135deg, #1a1a1a 0%, #2a2a2a 100%) !important;
            color: #E0E0E0 !important;
            border: 1px solid #4A90E2 !important;
            border-radius: 8px !important;
            box-shadow: 0 0 10px rgba(74,144,226,0.2);
        }
        .stSelectbox div {
            background: linear-gradient(135deg, #1a1a1a 0%, #2a2a2a 100%) !important;
            color: #E0E0E0 !important;
        }

        /* Buttons */
        .stButton > button {
            background: linear-gradient(135deg, #4A90E2 0%, #357ABD 100%) !important;
            color: #FFFFFF !important;
            border: none !important;
            border-radius: 8px !important;
            font-weight: 600 !important;
            padding: 0.5rem 1.2rem !important;
            transition: all 0.3s ease-in-out;
            box-shadow: 0 4px 15px rgba(74,144,226,0.3);
        }
        .stButton > button:hover {
            background: linear-gradient(135deg, #357ABD 0%, #2E5F8A 100%) !important;
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba(74,144,226,0.4);
        }

        /* Cards */
        .metric-card {
            background: linear-gradient(135deg, #1a1a1a 0%, #2a2a2a 100%);
            padding: 1rem;
            border-radius: 12px;
            border: 1px solid #4A90E2;
            margin: 0.5rem 0;
            box-shadow: 0 8px 25px rgba(0,0,0,0.3);
            backdrop-filter: blur(10px);
        }
        .feature-card {
            background: linear-gradient(135deg, #1a1a1a 0%, #2a2a2a 100%);
            padding: 1.5rem;
            border-radius: 15px;
            color: #E0E0E0;
            border: 1px solid #4A90E2;
            margin: 1rem 0;
            box-shadow: 0 10px 30px rgba(0,0,0,0.4);
            backdrop-filter: blur(10px);
            transition: all 0.3s ease;
        }
        .feature-card:hover {
            transform: translateY(-5px);
            box-shadow: 0 15px 40px rgba(74,144,226,0.2);
        }

        /* Info Boxes */
        .success-box, .warning-box {
            background: linear-gradient(135deg, #1a1a1a 0%, #2a2a2a 100%) !important;
            border: 1px solid #4A90E2 !important;
            color: #E0E0E0 !important;
            border-radius: 10px;
            box-shadow: 0 5px 20px rgba(0,0,0,0.3);
        }

        /* Tables & Charts */
        table, .dataframe {
            color: #E0E0E0 !important;
            background: linear-gradient(135deg, #1a1a1a 0%, #2a2a2a 100%) !important;
            border-radius: 10px;
            border: 1px solid #4A90E2;
        }

        /* Scrollbar */
        ::-webkit-scrollbar {
            width: 8px;
        }
        ::-webkit-scrollbar-track {
            background: #1a1a1a;
        }
        ::-webkit-scrollbar-thumb {
            background: #4A90E2;
            border-radius: 4px;
        }
        ::-webkit-scrollbar-thumb:hover {
            background: #357ABD;
        }
        </style>
        """
    else:
        return """
        <style>
        /* Light Theme */
        body, .stApp {
            background: linear-gradient(135deg, #FFFFFF 0%, #F8F9FA 25%, #FFFFFF 50%, #F8F9FA 75%, #FFFFFF 100%) !important;
            color: #2C3E50 !important;
            font-family: 'Inter', 'Roboto', 'Helvetica Neue', sans-serif !important;
        }

        /* Text Styling */
        .stMarkdown, .stText, .stWrite, p, div, span, label {
            color: #2C3E50 !important;
        }
        h1, h2, h3, h4, h5, h6 {
            color: #2C3E50 !important;
            font-weight: 700 !important;
        }
        .section-header {
            font-size: 1.8rem;
            font-weight: bold;
            margin-bottom: 1rem;
            border-bottom: 2px solid #3498DB;
            padding-bottom: 0.4rem;
            color: #2C3E50;
        }
        .main-header {
            font-size: 2.5rem;
            font-weight: 800;
            text-align: center;
            margin-bottom: 2rem;
            color: #2C3E50;
        }

        /* Sidebar */
        .sidebar .sidebar-content {
            background: linear-gradient(180deg, #FFFFFF 0%, #F8F9FA 100%) !important;
            border-right: 1px solid #E9ECEF;
        }
        .sidebar .sidebar-content * {
            color: #2C3E50 !important;
        }

        /* Inputs */
        .stTextInput input, .stTextArea textarea, .stSelectbox div[data-baseweb="select"] > div {
            background: #FFFFFF !important;
            color: #2C3E50 !important;
            border: 1px solid #BDC3C7 !important;
            border-radius: 8px !important;
        }
        .stSelectbox div {
            background: #FFFFFF !important;
            color: #2C3E50 !important;
        }

        /* Buttons */
        .stButton > button {
            background: linear-gradient(135deg, #3498DB 0%, #2980B9 100%) !important;
            color: #FFFFFF !important;
            border: none !important;
            border-radius: 8px !important;
            font-weight: 600 !important;
            padding: 0.5rem 1.2rem !important;
            transition: all 0.3s ease-in-out;
            box-shadow: 0 4px 15px rgba(52,152,219,0.3);
        }
        .stButton > button:hover {
            background: linear-gradient(135deg, #2980B9 0%, #1F5F8B 100%) !important;
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba(52,152,219,0.4);
        }

        /* Cards */
        .metric-card {
            background: linear-gradient(135deg, #FFFFFF 0%, #F8F9FA 100%);
            padding: 1rem;
            border-radius: 12px;
            border: 1px solid #E9ECEF;
            margin: 0.5rem 0;
            box-shadow: 0 4px 15px rgba(0,0,0,0.1);
        }
        .feature-card {
            background: linear-gradient(135deg, #FFFFFF 0%, #F8F9FA 100%);
            padding: 1.5rem;
            border-radius: 15px;
            color: #2C3E50;
            border: 1px solid #E9ECEF;
            margin: 1rem 0;
            box-shadow: 0 6px 20px rgba(0,0,0,0.1);
            transition: all 0.3s ease;
        }
        .feature-card:hover {
            transform: translateY(-3px);
            box-shadow: 0 10px 25px rgba(0,0,0,0.15);
        }

        /* Info Boxes */
        .success-box, .warning-box {
            background: linear-gradient(135deg, #FFFFFF 0%, #F8F9FA 100%) !important;
            border: 1px solid #BDC3C7 !important;
            color: #2C3E50 !important;
            border-radius: 10px;
            box-shadow: 0 3px 15px rgba(0,0,0,0.1);
        }

        /* Tables & Charts */
        table, .dataframe {
            color: #2C3E50 !important;
            background: #FFFFFF !important;
            border-radius: 10px;
            border: 1px solid #E9ECEF;
        }

        /* Scrollbar */
        ::-webkit-scrollbar {
            width: 8px;
        }
        ::-webkit-scrollbar-track {
            background: #F8F9FA;
        }
        ::-webkit-scrollbar-thumb {
            background: #BDC3C7;
            border-radius: 4px;
        }
        ::-webkit-scrollbar-thumb:hover {
            background: #95A5A6;
        }
        </style>
        """

# Apply theme CSS
st.markdown(get_theme_css(st.session_state.dark_mode), unsafe_allow_html=True)

# -------------------- SIDEBAR --------------------
with st.sidebar:
    st.title("⚡ Command Hub")
    
    # Theme toggle button
    col1, col2 = st.columns([1, 1])
    with col1:
        if st.button("☀️ Light" if not st.session_state.dark_mode else "🌙 Dark"):
            st.session_state.dark_mode = not st.session_state.dark_mode
            st.rerun()
    
    with col2:
        st.markdown(f"**{'Light' if not st.session_state.dark_mode else 'Dark'} Mode**")
    
    st.divider()

    main_choice = st.selectbox(
        "Navigate",
        [
            "🏠 Overview",
            "🐧 Linux",
            "🪟 Windows",
            "🐍 Python",
            "⚙️ DevOps",
            "☁️ Cloud",
            "🌐 Full-Stack",
            "📜 JavaScript"
        ],
        index=0
    )

    if main_choice == "⚙️ DevOps":
        sub_choice = st.selectbox("Select Tool", ["Docker", "Local Docker", "Jenkins", "Kubernetes"])
    elif main_choice == "☁️ Cloud":
        sub_choice = st.selectbox("Select Service", ["AWS EC2", "S3 Buckets", "IAM Roles", "EBS Volumes"])
    elif main_choice == "🌐 Full-Stack":
        sub_choice = st.selectbox("Select Module", ["Automation Tasks", "React/Node", "Database"])
    elif main_choice == "🐍 Python":
        sub_choice = st.selectbox(
            "Choose Task",
            [
                "Send WhatsApp Message", "Send Email", "Send SMS", "Make a Call",
                "Post on LinkedIn", "Post on X (Twitter)", "Post on Facebook", "Post on Instagram",
                "Send WhatsApp Image", "Web Scraping", "Take Screenshot", "System Monitor"
            ]
        )
    elif main_choice == "📜 JavaScript":
        sub_choice = st.selectbox(
            "Choose JS Task",
            [
                "Capture Photo", "Send Email via JS", "Send Captured Photo via Email",
                "Record Video & Email", "Send WhatsApp Message", "Send SMS via JS",
                "Show Current Location", "Google Maps Live View", "Route Navigation",
                "Nearby Grocery Stores", "Fetch Last Gmail Email", "Post to Social Media",
                "Track Most Viewed Products", "Get IP & Location"
            ]
        )
    else:
        sub_choice = None

# -------------------- MAIN CONTENT --------------------
if main_choice == "🏠 Overview":
    st.markdown('<h1 class="main-header">Hitesh Singh Automation Hub</h1>', unsafe_allow_html=True)

    col1, col2, col3, col4 = st.columns(4)
    with col1: st.markdown('<div class="metric-card"><b>40+</b><br>Automation Tasks</div>', unsafe_allow_html=True)
    with col2: st.markdown('<div class="metric-card"><b>4+</b><br>Cloud Integrations</div>', unsafe_allow_html=True)
    with col3: st.markdown('<div class="metric-card"><b>3+</b><br>DevOps Tools</div>', unsafe_allow_html=True)
    with col4: st.markdown('<div class="metric-card"><b>2+</b><br>Dev Platforms</div>', unsafe_allow_html=True)

    st.markdown('<h2 class="section-header">Core Features</h2>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        st.markdown('<div class="feature-card"><b>⚙️ DevOps Automation</b><br>Manage containers, pipelines, and deployments.</div>', unsafe_allow_html=True)
        st.markdown('<div class="feature-card"><b>☁️ Cloud Services</b><br>Control AWS EC2, S3, and more.</div>', unsafe_allow_html=True)
    with col2:
        st.markdown('<div class="feature-card"><b>🌐 Full-Stack Dev</b><br>React, Node, APIs, and databases.</div>', unsafe_allow_html=True)
        st.markdown('<div class="feature-card"><b>📜 JavaScript Tools</b><br>Media capture, location, and automation.</div>', unsafe_allow_html=True)

    st.markdown('<h2 class="section-header">Recent Activity</h2>', unsafe_allow_html=True)
    if os.path.exists("command_log.txt"):
        with open("command_log.txt", "r") as f:
            recent_commands = f.readlines()[-10:]
        if recent_commands:
            for cmd in recent_commands:
                st.text(f"• {cmd.strip()}")
        else:
            st.info("No recent activity yet.")
    else:
        st.info("Activity log will appear here.")

elif main_choice == "🐧 Linux":
    linux_section()
elif main_choice == "🪟 Windows":
    windows_section()
elif main_choice == "🐍 Python":
    python_automation_section(sub_choice)
elif main_choice == "⚙️ DevOps":
    devops_section(sub_choice)
elif main_choice == "☁️ Cloud":
    cloud_section(sub_choice)
elif main_choice == "🌐 Full-Stack":
    full_stack_section(sub_choice)
elif main_choice == "📜 JavaScript":
    if sub_choice:
        javascript_tasks_section(sub_choice)
    else:
        st.info("Please select a JavaScript task from the sidebar.")

# -------------------- FOOTER --------------------
if st.session_state.dark_mode:
    footer_color = "#4A90E2"
else:
    footer_color = "#3498DB"

st.markdown(f"""
<div style='text-align: center; color: {footer_color}; padding: 1rem;'>
    <p>Hitesh Singh Automation Hub | Built with Streamlit | v2.0</p>
    <p>© 2025 - All Rights Reserved</p>
</div>
""", unsafe_allow_html=True)
