import os
import numpy as np
import streamlit as st
import matplotlib.pyplot as plt
from sklearn.metrics import confusion_matrix, ConfusionMatrixDisplay, classification_report
from tensorflow.keras.preprocessing.image import load_img, img_to_array
from tensorflow.keras.models import load_model
import tempfile

try:
    import gdown
    GDOWN_AVAILABLE = True
except ImportError:
    GDOWN_AVAILABLE = False

# Define a dictionary of models with their respective Google Drive links and input sizes
model_info = {
    'CNN': {
        'url': 'https://drive.google.com/uc?id=1mtDtPtM-E7y20LlFlEPn1UI20fykFL2P',
        'input_size': (128, 128)
    },
    'ResNet50': {
        'url': 'https://drive.google.com/uc?id=1F47j2nr5JSa09mBWtUsWOkQYl5pLixqG',
        'input_size': (260, 260)
    },
    'EfficientNet': {
        'url': 'https://drive.google.com/uc?id=10mXZQWQ1RyGx6BqEsaJdcv8NcSKv-v8A',
        'input_size': (260, 260)
    },
    'DenseNet': {
        'url': 'https://drive.google.com/uc?id=14-7XGitYTJTYAksSI-LPS-b_lW7Dn8aC',
        'input_size': (224, 224)
    },
    'VGG19': {
        'url': 'https://drive.google.com/uc?id=19o-JaeGBDXpITObAVkII2sNFYp3qmGoH',
        'input_size': (224, 224)
    },
}

# Function to load images and labels
def load_data(folder_path, target_size):
    images = []
    labels = []
    for label, category in enumerate(['CANCER', 'NON CANCER']):
        category_folder = os.path.join(folder_path, category)
        if not os.path.exists(category_folder):
            st.warning(f"Folder not found: {category_folder}")
            continue
        for file_name in sorted(os.listdir(category_folder)):
            try:
                image_path = os.path.join(category_folder, file_name)
                image = load_img(image_path, target_size=target_size)
                image_array = img_to_array(image) / 255.0  # Normalize
                images.append(image_array)
                labels.append(label)
            except Exception:
                continue  # Skip corrupted images
    return np.array(images), np.array(labels)

# Function to download and load the model
def download_and_load_model(model_url, model_name):
    # Check for local model first
    local_model_path = f'./architecture/{model_name}.keras'
    if os.path.exists(local_model_path):
        try:
            st.toast(f"📁 Loaded local model {model_name}.keras")
            return load_model(local_model_path)
        except Exception as e:
            st.warning(f"Could not load local model: {e}")

    if not GDOWN_AVAILABLE:
        st.error("gdown is not available and no local model found.")
        return None

    # Create a temporary file for the model
    with tempfile.NamedTemporaryFile(suffix='.keras', delete=False) as tmp:
        model_temp_file = tmp.name

    # Download the model and show progress
    with st.spinner(f"Downloading {model_name} model..."):
        try:
            gdown.download(model_url, model_temp_file, quiet=True)
            st.toast("✅ Model downloaded successfully!")
        except Exception as e:
            st.error(f"Download failed: {e}")
            return None

    # Load the model from the temporary file
    try:
        model = load_model(model_temp_file)
        return model
    except Exception as e:
        st.error(f"Failed to load model: {e}")
        return None

# Function to evaluate the selected model
def evaluate_model(model, test_data_path, target_size):
    # Load new unseen data
    X_test, y_test = load_data(test_data_path, target_size)

    if len(X_test) == 0:
        st.error("No valid test images found.")
        return

    # Make predictions
    with st.spinner("Running predictions on test data..."):
        predictions = model.predict(X_test, verbose=0)
    predicted_classes = (predictions > 0.5).astype(int)

    # Calculate accuracy
    accuracy = np.mean(predicted_classes.flatten() == y_test.flatten())
    st.write(f'**Accuracy:** {accuracy:.4f} ({accuracy*100:.2f}%)')

    # Generate confusion matrix and classification report
    cm = confusion_matrix(y_test, predicted_classes)
    disp = ConfusionMatrixDisplay(confusion_matrix=cm, display_labels=["Cancer", "Non Cancer"])

    # Plot confusion matrix
    st.subheader('Confusion Matrix')
    fig, ax = plt.subplots(figsize=(8, 6))
    disp.plot(cmap=plt.cm.Blues, ax=ax)
    st.pyplot(fig)
    plt.close(fig)
    st.toast("✅ Confusion matrix created!")

    # Display classification report
    report = classification_report(y_test, predicted_classes, target_names=["Cancer", "Non Cancer"])
    st.subheader("Classification Report")
    st.text(report)
    st.toast("✅ Classification report created!")

# Streamlit app structure
def show_classify():
    st.title("Cancer Detection Model Evaluation")
    st.write("Select a model and evaluate it on the test dataset containing 'CANCER' and 'NON CANCER' images.")

    # User selects the model
    selected_model_name = st.selectbox("Choose a model", list(model_info.keys()))

    # Upload folder using Streamlit's text input
    test_data_path = st.text_input("Enter the path to the test data folder:", "./test")

    # Button to evaluate the model
    if st.button("Evaluate Model"):
        if not os.path.exists(test_data_path):
            st.error("The specified folder does not exist. Please check the path.")
            return

        # Check for required subfolders
        cancer_dir = os.path.join(test_data_path, "CANCER")
        non_cancer_dir = os.path.join(test_data_path, "NON CANCER")
        if not os.path.exists(cancer_dir) or not os.path.exists(non_cancer_dir):
            st.error("Test folder must contain 'CANCER' and 'NON CANCER' subfolders.")
            return

        model_details = model_info[selected_model_name]
        # Download and load the selected model
        model = download_and_load_model(model_details['url'], selected_model_name)
        if model is None:
            st.error("Could not load model. Please check model availability.")
            return

        # Get the input size for the selected model
        target_size = model_details['input_size']
        evaluate_model(model, test_data_path, target_size)

# Main function to run the app
if __name__ == "__main__":
    show_classify()
