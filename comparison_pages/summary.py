import os
import streamlit as st
from tensorflow.keras.models import load_model
import tempfile

try:
    import gdown
    GDOWN_AVAILABLE = True
except ImportError:
    GDOWN_AVAILABLE = False

# Define a function to show model summaries
def show_summary():
    # Define available models and their Google Drive links
    model_urls = {
        'CNN': 'https://drive.google.com/uc?id=1mtDtPtM-E7y20LlFlEPn1UI20fykFL2P',
        'ResNet50': 'https://drive.google.com/uc?id=1F47j2nr5JSa09mBWtUsWOkQYl5pLixqG',
        'EfficientNet': 'https://drive.google.com/uc?id=10mXZQWQ1RyGx6BqEsaJdcv8NcSKv-v8A',
        'VGG19': 'https://drive.google.com/uc?id=19o-JaeGBDXpITObAVkII2sNFYp3qmGoH',
        'DenseNet': 'https://drive.google.com/uc?id=14-7XGitYTJTYAksSI-LPS-b_lW7Dn8aC'
    }

    # Streamlit page title
    st.title("Model Summary Page")
    st.write("Select a model to view its architecture summary (layers, parameters, etc.)")

    # User selects a model from the dropdown
    selected_model_name = st.selectbox(
        "Choose a model to summarize", list(model_urls.keys()))

    if st.button("Summarize Model"):
        model = None

        # Try local model first
        local_model_path = f'./architecture/{selected_model_name}.keras'
        if os.path.exists(local_model_path):
            try:
                st.toast(f"📁 Loading local model {selected_model_name}.keras")
                with st.spinner(f"Loading {selected_model_name} model..."):
                    model = load_model(local_model_path)
            except Exception as e:
                st.warning(f"Could not load local model: {e}")

        # Try downloading if local failed
        if model is None and GDOWN_AVAILABLE:
            model_url = model_urls[selected_model_name]
            st.toast("📥 Downloading model...")
            with st.spinner("Downloading model..."):
                try:
                    with tempfile.NamedTemporaryFile(suffix='.keras', delete=False) as tmp:
                        model_temp_file = tmp.name
                    gdown.download(model_url, model_temp_file, quiet=True)
                    st.toast("✅ Downloaded successfully!")
                    model = load_model(model_temp_file)
                except Exception as e:
                    st.error(f"Failed to download model: {e}")

        if model is None:
            st.error("Could not load the model. Please ensure models are in the ./architecture/ folder.")
            return

        st.write(f"**Showing summary for the {selected_model_name} model:**")

        # Display the model's summary
        summary_str = []
        model.summary(print_fn=lambda x: summary_str.append(x))
        st.text("\n".join(summary_str))

        # Display key stats
        total_params = model.count_params()
        st.info(f"📊 Total Parameters: {total_params:,}")

        st.toast("✅ Summary created!")

# Main function to display the page
def main():
    show_summary()

if __name__ == "__main__":
    main()
