import streamlit as st
import json
import os
import pandas as pd
import base64
import io
from PIL import Image


def show_history():
    st.title("Prediction History")
    st.write("This section shows the history of all predictions and analyses made using the app.")

    # Check if the history JSON file exists
    history_file = 'prediction_history.json'

    if os.path.exists(history_file):
        try:
            # Load the history data from the JSON file
            with open(history_file, 'r') as file:
                prediction_history = json.load(file)

            if len(prediction_history) > 0:
                # Convert JSON to DataFrame for tabular display
                st.subheader("📊 Predictions Table")
                df = pd.DataFrame(prediction_history)
                st.dataframe(df, width='stretch')

                # Summary statistics
                st.subheader("📈 Summary Statistics")
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Total Predictions", len(prediction_history))
                with col2:
                    cancer_count = sum(1 for p in prediction_history if p.get('prediction') == 'Cancer')
                    st.metric("Cancer Detected", cancer_count)
                with col3:
                    non_cancer_count = sum(1 for p in prediction_history if p.get('prediction') == 'Non Cancer')
                    st.metric("Non-Cancer", non_cancer_count)

                # Show raw JSON in expander
                with st.expander("🔍 View Raw JSON Data"):
                    st.json(prediction_history)

                # Clear history button
                if st.button("🗑️ Clear History"):
                    with open(history_file, 'w') as f:
                        json.dump([], f)
                    st.success("History cleared!")
                    st.rerun()
            else:
                st.info("No prediction history found. Make predictions first!")
        except (json.JSONDecodeError, IOError) as e:
            st.error(f"Error reading history file: {e}")
    else:
        st.info("No prediction history file exists yet. Save predictions from the Image Prediction page first.")

    # Display sidebar logo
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
