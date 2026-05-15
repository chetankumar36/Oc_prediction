import os
from PIL import Image
from tensorflow.keras.models import load_model
import numpy as np

# Import the exact preprocessing logic from your Streamlit app
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from app_pages.Image_prediction import preprocess_for_model, get_prediction_result

def test_predictions():
    print("Loading the retrained ResNet50 model...")
    model = load_model('./architecture/ResNet50.keras')
    
    test_images = {
        "CANCER": "test/CANCER/001.jpeg",
        "NON CANCER": "test/NON CANCER/001.jpeg"
    }
    
    target_size = (260, 260) # ResNet50 size
    
    print("\n" + "="*50)
    print("Testing Predictions (Using exact Streamlit app logic)")
    print("="*50)
    
    for true_label, img_path in test_images.items():
        if not os.path.exists(img_path):
            print(f"Error: {img_path} not found.")
            continue
            
        print(f"\nProcessing {true_label} image...")
        
        # Load exactly like the app
        image = Image.open(img_path).convert('RGB')
        
        # Preprocess exactly like the app
        image_array = preprocess_for_model(image, "ResNet50", target_size)
        
        # Predict exactly like the app
        prediction_value = model.predict(image_array, verbose=0)
        
        # Format result exactly like the app
        predicted_label, confidence = get_prediction_result(prediction_value[0][0])
        
        print(f"True Label: {true_label}")
        print(f"Predicted : {predicted_label}")
        print(f"Confidence: {confidence * 100:.2f}%")
        
        if true_label == predicted_label.upper() or (true_label == "CANCER" and predicted_label == "Cancer") or (true_label == "NON CANCER" and predicted_label == "Non Cancer"):
            print("[CORRECT] PREDICTION MATCHES!")
        else:
            print("[INCORRECT] PREDICTION DOES NOT MATCH!")

if __name__ == "__main__":
    test_predictions()
