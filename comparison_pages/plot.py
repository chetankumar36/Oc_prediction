import os
import streamlit as st
from tensorflow.keras.models import load_model
import tempfile
from PIL import Image as PILImage
import io

try:
    import gdown
    GDOWN_AVAILABLE = True
except ImportError:
    GDOWN_AVAILABLE = False

# Check if graphviz/pydot is available for plot_model
try:
    from tensorflow.keras.utils import plot_model
    PLOT_MODEL_AVAILABLE = True
except ImportError:
    PLOT_MODEL_AVAILABLE = False


def show_plots():
    st.title("Neural Network Model Architecture Visualization")

    # Define a dictionary of models with their respective Google Drive links
    model_info = {
        'CNN': {
            'url': 'https://drive.google.com/uc?id=1mtDtPtM-E7y20LlFlEPn1UI20fykFL2P',
        },
        'ResNet50': {
            'url': 'https://drive.google.com/uc?id=1F47j2nr5JSa09mBWtUsWOkQYl5pLixqG',
        },
        'EfficientNet': {
            'url': 'https://drive.google.com/uc?id=10mXZQWQ1RyGx6BqEsaJdcv8NcSKv-v8A',
        },
        'VGG19': {
            'url': 'https://drive.google.com/uc?id=19o-JaeGBDXpITObAVkII2sNFYp3qmGoH',
        },
        'DenseNet': {
            'url': 'https://drive.google.com/uc?id=14-7XGitYTJTYAksSI-LPS-b_lW7Dn8aC',
        }
    }

    # Map model names to pre-generated architecture images
    architecture_images = {
        'CNN': './architecture/cnn_model.png',
        'ResNet50': './architecture/resnet50_architecture.png',
        'EfficientNet': './architecture/efficientnetb2_model.png',
        'VGG19': './architecture/vgg19_model.png',
        'DenseNet': './architecture/densenet121_model.png',
    }

    # User selects the model
    selected_model_name = st.selectbox("Choose a model", list(model_info.keys()))

    # First try to show pre-generated architecture images
    pre_generated = architecture_images.get(selected_model_name)
    if pre_generated and os.path.exists(pre_generated):
        st.subheader(f"📐 {selected_model_name} Architecture (Pre-generated)")
        img = PILImage.open(pre_generated)
        st.image(img, caption=f'{selected_model_name} Architecture', width='stretch')

        # Download button for pre-generated image
        with open(pre_generated, 'rb') as f:
            img_data = f.read()
        st.download_button(
            label="📥 Download Architecture Image",
            data=img_data,
            file_name=f"{selected_model_name}_architecture.png",
            mime="image/png"
        )
        return

    # Button to generate plot from model
    if st.button("Plot Model Architecture"):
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
            model_url = model_info[selected_model_name]['url']
            with tempfile.NamedTemporaryFile(suffix='.keras', delete=False) as tmp:
                model_temp_file = tmp.name
            with st.spinner("Downloading model..."):
                try:
                    gdown.download(model_url, model_temp_file, quiet=True)
                    model = load_model(model_temp_file)
                    st.success("✅ Model downloaded successfully!")
                except Exception as e:
                    st.error(f"Download failed: {e}")

        if model is None:
            st.error("Could not load model. Please ensure models are in ./architecture/ folder.")
            return

        # Try to generate architecture plot
        if PLOT_MODEL_AVAILABLE:
            try:
                with st.spinner("Creating architecture plot..."):
                    with tempfile.NamedTemporaryFile(delete=False, suffix='.png') as tmpfile:
                        plot_model(model, to_file=tmpfile.name, show_shapes=True,
                                   show_layer_names=True, dpi=150)
                        tmpfile.seek(0)
                        img_data = tmpfile.read()

                caption = f'{selected_model_name} Architecture'
                st.image(img_data, caption=caption, width='stretch')

                st.download_button(
                    label="📥 Download Model Architecture Plot",
                    data=img_data,
                    file_name=f"{selected_model_name}_architecture.png",
                    mime="image/png"
                )
                st.toast("✅ Plot created!")
            except Exception as e:
                st.warning(f"Could not generate plot (graphviz may not be installed): {e}")
                # Fallback: show text summary
                st.subheader("Model Summary (Text)")
                summary_str = []
                model.summary(print_fn=lambda x: summary_str.append(x))
                st.text("\n".join(summary_str))
        else:
            # Fallback: show text summary
            st.warning("plot_model is not available (graphviz/pydot not installed). Showing text summary instead.")
            st.subheader("Model Summary (Text)")
            summary_str = []
            model.summary(print_fn=lambda x: summary_str.append(x))
            st.text("\n".join(summary_str))


if __name__ == "__main__":
    show_plots()
