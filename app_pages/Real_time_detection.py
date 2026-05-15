import os
import numpy as np
import streamlit as st
from tensorflow.keras.preprocessing.image import img_to_array
from tensorflow.keras.models import load_model
import base64
import io
from PIL import Image
import tempfile

# Try importing optional dependencies
try:
    import gdown
    GDOWN_AVAILABLE = True
except ImportError:
    GDOWN_AVAILABLE = False

try:
    import cv2
    CV2_AVAILABLE = True
except ImportError:
    CV2_AVAILABLE = False

# Define the model links with target sizes
model_links = {
    'CNN': {
        'url': 'https://drive.google.com/uc?id=1mtDtPtM-E7y20LlFlEPn1UI20fykFL2P',
        'target_size': (128, 128)
    },
    'ResNet50': {
        'url': 'https://drive.google.com/uc?id=1F47j2nr5JSa09mBWtUsWOkQYl5pLixqG',
        'target_size': (260, 260)
    },
    'EfficientNet': {
        'url': 'https://drive.google.com/uc?id=10mXZQWQ1RyGx6BqEsaJdcv8NcSKv-v8A',
        'target_size': (260, 260)
    },
    'DenseNet': {
        'url': 'https://drive.google.com/uc?id=14-7XGitYTJTYAksSI-LPS-b_lW7Dn8aC',
        'target_size': (224, 224)
    },
    'VGG19': {
        'url': 'https://drive.google.com/uc?id=19o-JaeGBDXpITObAVkII2sNFYp3qmGoH',
        'target_size': (224, 224)
    },
}


def load_model_safe(model_name):
    """Load model from local architecture folder or create demo."""
    local_model_path = f'./architecture/{model_name}.keras'
    if os.path.exists(local_model_path):
        try:
            return load_model(local_model_path), False
        except Exception as e:
            st.warning(f"Could not load local model: {e}")

    # Try Google Drive download
    if GDOWN_AVAILABLE:
        model_url = model_links[model_name]['url']
        try:
            with tempfile.NamedTemporaryFile(suffix='.keras', delete=False) as tmp:
                temp_file = tmp.name
            with st.spinner(f"Downloading {model_name}..."):
                gdown.download(model_url, temp_file, quiet=True, use_cookies=False)
            if os.path.exists(temp_file) and os.path.getsize(temp_file) > 1000:
                return load_model(temp_file), False
        except Exception:
            pass

    # Fallback: create demo model
    from tensorflow.keras.models import Sequential
    from tensorflow.keras.layers import Conv2D, MaxPooling2D, Flatten, Dense, Dropout
    target_size = model_links[model_name]['target_size']
    demo = Sequential([
        Conv2D(32, (3, 3), activation='relu', input_shape=(*target_size, 3)),
        MaxPooling2D((2, 2)),
        Conv2D(64, (3, 3), activation='relu'),
        MaxPooling2D((2, 2)),
        Flatten(),
        Dense(64, activation='relu'),
        Dropout(0.5),
        Dense(1, activation='sigmoid')
    ])
    demo.compile(optimizer='adam', loss='binary_crossentropy', metrics=['accuracy'])
    return demo, True


def predict_image(model, image_pil, target_size):
    """Predict on a PIL Image."""
    img = image_pil.resize(target_size)
    arr = img_to_array(img)
    arr = np.expand_dims(arr, axis=0) / 255.0
    prediction = model.predict(arr, verbose=0)
    prob = float(prediction[0][0])
    if prob > 0.5:
        return 'Non Cancer', prob
    return 'Cancer', 1 - prob


def show_real_time_detection():
    st.title('Real-Time Oral Cancer Detection')

    st.markdown("""
    📸 **How it works:** Use your device camera to capture an image, 
    then the selected model will analyze it for signs of oral cancer.
    """)

    # Model selection
    model_selection = st.selectbox("Select a model", list(model_links.keys()), key="rt_model")
    target_size = model_links[model_selection]['target_size']

    # Use Streamlit's built-in camera input (works across all platforms)
    st.subheader("📷 Capture from Camera")
    camera_image = st.camera_input("Take a picture for analysis")

    if camera_image is not None:
        # Load the image
        image = Image.open(camera_image).convert('RGB')
        st.image(image, caption="Captured Image", width='stretch')

        if st.button("🔍 Analyze Image", key="analyze_camera"):
            with st.spinner(f"Loading {model_selection} model..."):
                model, is_demo = load_model_safe(model_selection)

            if is_demo:
                st.warning("⚠️ Using demo model - results are for testing only")

            with st.spinner("Analyzing image..."):
                result, confidence = predict_image(model, image, target_size)

            # Display results
            st.subheader("Results:")
            col1, col2 = st.columns(2)
            with col1:
                if result == 'Cancer':
                    st.error(f"⚠️ **Prediction: {result}**")
                    st.warning("Please consult a healthcare professional immediately.")
                else:
                    st.success(f"✅ **Prediction: {result}**")
                    st.info("No signs of cancer detected. Regular check-ups are still recommended.")
            with col2:
                st.metric("Confidence", f"{confidence*100:.1f}%")
                st.metric("Model Used", model_selection)

    # Also allow file upload as alternative
    st.subheader("📁 Or Upload an Image")
    uploaded_file = st.file_uploader("Upload an oral image", type=["jpg", "jpeg", "png"], key="rt_upload")

    if uploaded_file is not None:
        image = Image.open(uploaded_file).convert('RGB')
        st.image(image, caption="Uploaded Image", width=400)

        if st.button("🔍 Analyze Uploaded Image", key="analyze_upload"):
            with st.spinner(f"Loading {model_selection} model..."):
                model, is_demo = load_model_safe(model_selection)

            if is_demo:
                st.warning("⚠️ Using demo model - results are for testing only")

            with st.spinner("Analyzing image..."):
                result, confidence = predict_image(model, image, target_size)

            # Display results
            st.subheader("Results:")
            col1, col2 = st.columns(2)
            with col1:
                if result == 'Cancer':
                    st.error(f"⚠️ **Prediction: {result}**")
                    st.warning("Please consult a healthcare professional immediately.")
                else:
                    st.success(f"✅ **Prediction: {result}**")
                    st.info("No signs of cancer detected. Regular check-ups are still recommended.")
            with col2:
                st.metric("Confidence", f"{confidence*100:.1f}%")
                st.metric("Model Used", model_selection)

    # Display logo in sidebar
    try:
        logo_path = "./assets/logo.png"
        if os.path.exists(logo_path):
            logo_image = Image.open(logo_path)
            buffered = io.BytesIO()
            logo_image.save(buffered, format="PNG")
            logo_base64 = base64.b64encode(buffered.getvalue()).decode()
            st.sidebar.markdown(
                f"""
                <img src="data:image/png;base64,{logo_base64}"
                    style="border-radius: 30px; box-shadow: 0 4px 8px rgba(0, 0, 0, 0.2); width: 90%; height: auto;" />
                """, unsafe_allow_html=True
            )
    except Exception:
        pass


# Main function to run the app
if __name__ == "__main__":
    show_real_time_detection()
