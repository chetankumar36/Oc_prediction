import numpy as np
import streamlit as st
from tensorflow.keras.preprocessing.image import load_img, img_to_array
from tensorflow.keras.models import load_model
import io
import zipfile
from PIL import Image
import matplotlib.pyplot as plt
import json
import random
import os
import base64
import tempfile

# Try importing gdown - not critical if local models exist
try:
    import gdown
    GDOWN_AVAILABLE = True
except ImportError:
    GDOWN_AVAILABLE = False

# Try importing model-specific preprocessors
try:
    from tensorflow.keras.applications import resnet50, vgg19, densenet, efficientnet
except ImportError:
    resnet50 = vgg19 = densenet = efficientnet = None

# Define the model links and their target sizes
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

# Initialize session state variables
if 'saved_predictions' not in st.session_state:
    st.session_state.saved_predictions = []
if 'predictions' not in st.session_state:
    st.session_state.predictions = []
if 'uploaded_images' not in st.session_state:
    st.session_state.uploaded_images = []
if 'model_temp_file' not in st.session_state:
    st.session_state.model_temp_file = None
if 'model_is_demo' not in st.session_state:
    st.session_state.model_is_demo = False

def load_existing_predictions():
    if os.path.exists('prediction_history.json'):
        try:
            with open('prediction_history.json', 'r') as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return []
    return []

# Load existing predictions into session state
st.session_state.saved_predictions = load_existing_predictions()

def save_predictions_to_history(uploaded_files, predictions, model_name):
    prediction_data = []
    for i, uploaded_file in enumerate(uploaded_files):
        prediction_label, confidence = get_prediction_result(predictions[i][0][0])
        # Apply per-model inversion if user toggled it
        invert_flag = st.session_state.get(f"invert_{model_name}", False)
        if invert_flag:
            prediction_label = 'Cancer' if prediction_label == 'Non Cancer' else 'Non Cancer'
        prediction_data.append({
            'file_name': uploaded_file.name,
            'model_used': model_name,
            'prediction': prediction_label,
            'confidence': round(confidence * 100, 2)
        })

    st.session_state.saved_predictions.extend(prediction_data)

    with open('prediction_history.json', 'w') as f:
        json.dump(st.session_state.saved_predictions, f, indent=4)
    st.success("Predictions saved to history successfully.")

cancer_warning_messages = [
    "Please consult a doctor immediately.",
    "We recommend scheduling a medical check-up soon.",
    "It's crucial to seek medical advice right away.",
    "Contact your healthcare provider for further examination.",
    "This result may be concerning. Please consult a specialist."
]


def get_prediction_result(prediction_value):
    """Convert a sigmoid output into the app's Cancer / Non Cancer labels."""
    probability = float(np.squeeze(prediction_value))
    if probability > 0.5:
        return 'Non Cancer', probability
    return 'Cancer', 1 - probability


def preprocess_for_model(image: Image.Image, model_name: str, target_size):
    """Resize and apply model-specific preprocessing.

    Returns a numpy array shaped (1, h, w, 3) suitable for model.predict.
    """
    img = image.resize(target_size)
    arr = img_to_array(img)
    arr = np.expand_dims(arr, axis=0)

    # Model-specific preprocessing
    try:
        if model_name.lower().startswith('resnet') and resnet50:
            return resnet50.preprocess_input(arr)
        if model_name.lower().startswith('vgg') and vgg19:
            return vgg19.preprocess_input(arr)
        if model_name.lower().startswith('efficient') and efficientnet:
            return efficientnet.preprocess_input(arr)
        if model_name.lower().startswith('dense') and densenet:
            return densenet.preprocess_input(arr)
    except Exception:
        pass

    return arr / 255.0


def create_demo_model(model_name, target_size):
    """Creates a simple demo model for testing without requiring downloads"""
    from tensorflow.keras.models import Sequential
    from tensorflow.keras.layers import Conv2D, MaxPooling2D, Flatten, Dense, Dropout

    with st.spinner(f"Creating demo {model_name} model..."):
        demo_model = Sequential([
            Conv2D(32, (3, 3), activation='relu', input_shape=(*target_size, 3)),
            MaxPooling2D((2, 2)),
            Conv2D(64, (3, 3), activation='relu'),
            MaxPooling2D((2, 2)),
            Conv2D(64, (3, 3), activation='relu'),
            MaxPooling2D((2, 2)),
            Flatten(),
            Dense(128, activation='relu'),
            Dropout(0.5),
            Dense(64, activation='relu'),
            Dropout(0.3),
            Dense(1, activation='sigmoid')
        ])
        demo_model.compile(optimizer='adam', loss='binary_crossentropy', metrics=['accuracy'])
        st.toast("✅ Demo model created successfully!")
        return demo_model


def download_and_load_model_safe(model_url, model_name, target_size, max_retries=2, enable_demo=True):
    """
    Downloads and loads the model with enhanced error handling.
    Falls back to demo mode if Google Drive is inaccessible.
    """
    # Check for local model first
    local_model_path = f'./architecture/{model_name}.keras'
    if os.path.exists(local_model_path):
        try:
            st.toast(f"📁 Loading {model_name} from local storage...")
            with st.spinner(f"Loading {model_name} model..."):
                model = load_model(local_model_path)
                st.session_state.model_is_demo = False
                return model
        except Exception as e:
            st.warning(f"Could not load local model: {str(e)}")

    # Try to download from Google Drive
    if GDOWN_AVAILABLE and st.session_state.model_temp_file is None:
        temp_file = None
        last_error = None

        for attempt in range(max_retries):
            try:
                with tempfile.NamedTemporaryFile(suffix='.keras', delete=False) as tmp:
                    temp_file = tmp.name
                    st.session_state.model_temp_file = temp_file

                st.info(f"📥 Downloading {model_name} (Attempt {attempt + 1}/{max_retries})...")
                gdown.download(model_url, temp_file, quiet=True, use_cookies=False)

                # Verify file was downloaded
                if os.path.exists(temp_file) and os.path.getsize(temp_file) > 1000:
                    st.success(f"✅ {model_name} downloaded successfully!")
                    st.session_state.model_is_demo = False
                    return load_model(temp_file)
                else:
                    raise Exception("Downloaded file is invalid or empty")

            except Exception as e:
                last_error = str(e)
                st.session_state.model_temp_file = None
                if temp_file and os.path.exists(temp_file):
                    try:
                        os.remove(temp_file)
                    except OSError:
                        pass

                if attempt < max_retries - 1:
                    st.warning(f"⚠️ Download failed. Retrying... ({max_retries - attempt - 1} attempts left)")
                else:
                    break

    # Try loading from previously cached temp file
    if st.session_state.model_temp_file and os.path.exists(st.session_state.model_temp_file):
        try:
            st.session_state.model_is_demo = False
            return load_model(st.session_state.model_temp_file)
        except Exception:
            st.session_state.model_temp_file = None

    # If all else fails and demo mode enabled
    if enable_demo:
        st.warning("⚠️ Could not load trained model. Switching to DEMO MODE")
        st.session_state.model_is_demo = True
        st.info("""
        **DEMO MODE ACTIVE** - Using a temporary model for testing
    
        To use real models:
        1. Download models manually and place in `./architecture/` folder
        2. Ensure Google Drive links are publicly accessible
        3. Check your internet connection
        """)
        return create_demo_model(model_name, target_size)
    else:
        st.error(f"❌ Failed to load {model_name}. No model available.")
        raise Exception("Model loading failed")


def show_image_prediction():
    # Streamlit UI
    st.title('Oral Cancer Detection Model Evaluation')

    # Help section
    with st.expander("ℹ️ **How to Use & Troubleshoot**", expanded=False):
        st.markdown("""
        **Steps to Predict:**
        1. Select a model from the dropdown
        2. Upload one or more images (JPG, PNG)
        3. Click **Predict** button
        4. Wait for model to load and process
        5. View predictions and save if needed
        
        **Troubleshooting:**
        - **Model loading errors**: Models are loaded from `./architecture/` folder
        - **Slow first run**: TensorFlow initialization takes time on first use
        - **Persisting errors**: Try clicking "Retry Prediction"
        """)

    # Model selection
    model_selection = st.selectbox("Select a model", list(model_links.keys()))
    invert_key = f"invert_{model_selection}"
    invert_choice = st.checkbox("Invert prediction mapping for this model", value=st.session_state.get(invert_key, False))
    st.session_state[invert_key] = invert_choice

    # Upload images
    uploaded_files = st.file_uploader("Upload images for prediction", type=["jpg", "jpeg", "png"], accept_multiple_files=True)

    if 'Predict' not in st.session_state:
        st.session_state.Predict = False

    # Show Predict button only if images are uploaded
    if uploaded_files:
        if st.button('Predict'):
            st.session_state.Predict = True

        if st.session_state.Predict:
            st.info("Loading the model. This may take a few moments...")

            model_url = model_links[model_selection]['url']
            target_size = model_links[model_selection]['target_size']
            try:
                with st.spinner("Loading model..."):
                    model_to_use = download_and_load_model_safe(
                        model_url,
                        model_selection,
                        target_size,
                        max_retries=2,
                        enable_demo=True
                    )

                # Process uploaded images
                st.session_state.predictions = []
                st.session_state.uploaded_images = list(uploaded_files)

                with st.spinner("Processing images..."):
                    for uploaded_file in uploaded_files:
                        # Load and preprocess image
                        uploaded_file.seek(0)
                        image = Image.open(uploaded_file).convert('RGB')
                        # Prepare model-specific input
                        image_array = preprocess_for_model(image, model_selection, target_size)

                        # Get prediction
                        prediction = model_to_use.predict(image_array, verbose=0)
                        st.session_state.predictions.append(prediction)

                st.toast("✨ Images predicted successfully!")

                if st.session_state.model_is_demo:
                    st.warning("Demo mode is active, so these results are only placeholders and are not clinically reliable.")

                # Display predictions
                st.subheader('Predictions:')
                for i, uploaded_file in enumerate(st.session_state.uploaded_images):
                    uploaded_file.seek(0)
                    image = Image.open(uploaded_file)
                    pred_value = st.session_state.predictions[i][0][0]
                    prediction_label, confidence = get_prediction_result(pred_value)
                    # Apply inversion if the user toggled it for this model
                    if st.session_state.get(invert_key, False):
                        prediction_label = 'Cancer' if prediction_label == 'Non Cancer' else 'Non Cancer'

                    col1, col2 = st.columns([2, 1])
                    with col1:
                        st.image(image, caption=f'Predicted: {prediction_label} ({confidence*100:.1f}%)', width=300)
                    with col2:
                        if prediction_label == 'Cancer':
                            st.warning("⚠️ Possible Cancer Detected")
                            warning_message = random.choice(cancer_warning_messages)
                            st.info(warning_message)
                        else:
                            st.success("✅ Non-cancerous")

            except Exception as e:
                st.session_state.Predict = False
                st.error(f"Error during prediction: {str(e)}")
                st.info("Please try again or use an alternative model.")

    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button('🔄 Retry Prediction', key='retry_btn'):
            st.session_state.Predict = False
            st.session_state.model_temp_file = None  # Reset model cache for fresh download
            st.rerun()

    with col2:
        if st.button('🗑️ Clear All', key='clear_btn'):
            st.session_state.predictions = []
            st.session_state.uploaded_images = []
            st.session_state.model_temp_file = None
            st.session_state.model_is_demo = False
            st.session_state.Predict = False
            st.success("Cleared all predictions and uploaded images.")
            st.rerun()

    with col3:
        if len(st.session_state.predictions) > 0 and len(st.session_state.uploaded_images) > 0:
            if st.button('💾 Save Predictions', key='save_btn'):
                try:
                    save_predictions_to_history(
                        st.session_state.uploaded_images, st.session_state.predictions, model_selection)
                except Exception as e:
                    st.error(f"Error saving predictions: {str(e)}")

    # Download predictions functionality
    if len(st.session_state.predictions) > 0 and len(st.session_state.uploaded_images) > 0:
        prediction_images = []
        for i, uploaded_file in enumerate(st.session_state.uploaded_images):
            uploaded_file.seek(0)
            actual, confidence = get_prediction_result(st.session_state.predictions[i][0][0])
            image = Image.open(uploaded_file)
            pred_image = image.copy()
            fig, ax = plt.subplots()
            ax.imshow(pred_image)
            ax.axis('off')
            ax.set_title(f'Predicted: {actual} ({confidence*100:.1f}%)')
            buf = io.BytesIO()
            fig.savefig(buf, format='png', bbox_inches='tight', pad_inches=0)
            plt.close(fig)
            buf.seek(0)
            prediction_images.append((buf, f'prediction_{i + 1}.png'))

        # Create zip file for download
        zip_buffer = io.BytesIO()
        with zipfile.ZipFile(zip_buffer, 'w') as zf:
            for image_buf, filename in prediction_images:
                zf.writestr(filename, image_buf.getvalue())
        zip_buffer.seek(0)

        st.download_button(
            label="📥 Download Predictions",
            data=zip_buffer,
            file_name='predictions.zip',
            mime='application/zip'
        )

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


# Call the function to show image prediction
if __name__ == "__main__":
    show_image_prediction()
