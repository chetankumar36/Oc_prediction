import streamlit as st
from PIL import Image
import json
import base64
import io
import sys
import os

# Handle imports with fallbacks
try:
    from streamlit_option_menu import option_menu
except ImportError:
    st.error("streamlit-option-menu is not installed. Please run: pip install streamlit-option-menu")
    sys.exit()

try:
    from streamlit_lottie import st_lottie
except ImportError:
    def st_lottie(data, **kwargs):
        st.warning("Lottie animations not available. Please install: pip install streamlit-lottie==0.0.5")

# Set the page configuration with a tongue or mouth emoji as the page icon
st.set_page_config(
    page_title="Oral Cancer Detection",
    page_icon="🦷",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize common Streamlit session state keys used across pages
if 'predictions' not in st.session_state:
    st.session_state['predictions'] = []
if 'uploaded_images' not in st.session_state:
    st.session_state['uploaded_images'] = []
if 'saved_predictions' not in st.session_state:
    st.session_state['saved_predictions'] = []
if 'model_temp_file' not in st.session_state:
    st.session_state['model_temp_file'] = None
if 'Predict' not in st.session_state:
    st.session_state['Predict'] = False
if 'model_is_demo' not in st.session_state:
    st.session_state['model_is_demo'] = False

# Load and display logo with error handling
try:
    if os.path.exists("./assets/logo1.png"):
        logo_img = Image.open("./assets/logo1.png")
        st.sidebar.image(logo_img, width='stretch')
except Exception as e:
    pass  # Silently skip logo if it can't be loaded

st.sidebar.title("Oral Cancer Detection")

# Add enhanced CSS for better styling
st.markdown(
    """
    <style>
    /* Remove iframe sandbox warnings */
    iframe {
        border: none;
    }
    
    .streamlit-spinner {
        background-color: white;
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 4px 8px rgba(0, 0, 0, 0.2);
        display: flex;
        justify-content: center;
        align-items: center;
    }
    
    /* Improve sidebar styling */
    .sidebar-content {
        padding: 1rem;
    }
    
    /* Suppress feature warnings */
    [data-testid="stMetricValue"] {
        font-size: 1.5rem;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# Function to display the selected page
def display_page(page_name):
    try:
        with st.spinner("Loading..."):
            if page_name == "Home":
                from app_pages.Home import show_home_content
                show_home_content()
            elif page_name == "About":
                from app_pages.About import show_about
                show_about()
            elif page_name == "Model Comparison":
                from app_pages.Model_comparison import show_model_comparison
                show_model_comparison()
            elif page_name == "Image Prediction":
                from app_pages.Image_prediction import show_image_prediction
                show_image_prediction()
            elif page_name == "Real-Time Detection":
                from app_pages.Real_time_detection import show_real_time_detection
                show_real_time_detection()
            elif page_name == "History":
                from app_pages.History import show_history
                show_history()
    except ImportError as e:
        st.error(f"Failed to load page: {str(e)}")
    except Exception as e:
        st.error(f"An error occurred: {str(e)}")

# Sidebar for navigation using option_menu
try:
    with st.sidebar:
        selected_page = option_menu(
            menu_title=None,
            options=["Home", "About", "Model Comparison", "Image Prediction",
                     "Real-Time Detection", "History"],
            icons=["house", "info-circle", "list-task", "image", "camera-video",
                   "clock-history"],
            menu_icon="cast",
            default_index=0,
            orientation="vertical",
        )
    
    # Call the function to display the selected page
    display_page(selected_page)
except Exception as e:
    st.error(f"Navigation menu error: {str(e)}")
    st.info("Please refresh the page or clear your browser cache.")
