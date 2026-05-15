"""
Diagnostic script - tests model loading, shapes, and prediction pipeline.
Run: python diagnose.py
"""
import os
import sys
import numpy as np

print("=" * 60)
print("ORAL CANCER DETECTION - DIAGNOSTIC REPORT")
print("=" * 60)

# ─── 1. IMPORT CHECKS ───
print("\n[1] IMPORT CHECKS")
imports_ok = True
for pkg in ["streamlit", "tensorflow", "numpy", "PIL", "cv2",
            "sklearn", "matplotlib", "pandas", "gdown",
            "streamlit_option_menu", "streamlit_lottie"]:
    try:
        __import__(pkg)
        print(f"  [SUCCESS] {pkg}")
    except ImportError as e:
        print(f"  [ERROR] {pkg}: {e}")
        imports_ok = False

# ─── 2. ASSET CHECKS ───
print("\n[2] ASSET / FILE CHECKS")
required_files = [
    "./assets/lottie.json", "./assets/lottie2.json",
    "./assets/logo.jpg", "./assets/logo.png", "./assets/logo1.png",
    "./assets/flow.jpg", "./assets/diff.png", "./assets/diff2.png",
]
for f in required_files:
    exists = os.path.exists(f)
    size = os.path.getsize(f) if exists else 0
    status = "[SUCCESS]" if exists else "[ERROR]"
    print(f"  {status} {f}" + (f" ({size:,} bytes)" if exists else ""))

# ─── 3. MODEL FILE CHECKS ───
print("\n[3] MODEL FILE CHECKS")
models = {
    "CNN":         {"path": "./architecture/CNN.keras",         "target": (128, 128)},
    "ResNet50":    {"path": "./architecture/ResNet50.keras",    "target": (260, 260)},
    "EfficientNet":{"path": "./architecture/EfficientNet.keras","target": (260, 260)},
    "DenseNet":    {"path": "./architecture/DenseNet.keras",    "target": (224, 224)},
    "VGG19":       {"path": "./architecture/VGG19.keras",       "target": (224, 224)},
}

from tensorflow.keras.models import load_model
import tensorflow as tf
print(f"  TensorFlow version: {tf.__version__}")

model_results = {}
for name, info in models.items():
    path = info["path"]
    if not os.path.exists(path):
        print(f"  [ERROR] {name}: file not found at {path}")
        model_results[name] = None
        continue

    size_mb = os.path.getsize(path) / (1024*1024)
    try:
        model = load_model(path)
        input_shape = model.input_shape   # e.g. (None, 128, 128, 3)
        output_shape = model.output_shape # e.g. (None, 1)
        num_params = model.count_params()
        print(f"  [SUCCESS] {name}: loaded | input={input_shape} | output={output_shape} | params={num_params:,} | size={size_mb:.1f}MB")
        model_results[name] = model
    except Exception as e:
        print(f"  [ERROR] {name}: load failed - {e}")
        model_results[name] = None

# ─── 4. PREDICTION PIPELINE TEST ───
print("\n[4] PREDICTION PIPELINE TEST (dummy images)")
from PIL import Image
from tensorflow.keras.preprocessing.image import img_to_array

def preprocess(image_pil, target_size, normalize=True):
    img = image_pil.resize(target_size)
    arr = img_to_array(img)
    arr = np.expand_dims(arr, axis=0)
    if normalize:
        arr = arr / 255.0
    return arr

for name, model in model_results.items():
    if model is None:
        print(f"  [WARNING] {name}: skipped (model not loaded)")
        continue
    target = models[name]["target"]
    # Create a dummy RGB image
    dummy = Image.fromarray(np.random.randint(0, 255, (*target, 3), dtype=np.uint8))
    arr = preprocess(dummy, target)

    try:
        pred = model.predict(arr, verbose=0)
        prob = float(pred[0][0])
        label = "Non Cancer" if prob >= 0.5 else "Cancer"
        nan_check = "[WARNING] NaN!" if np.isnan(prob) else ""
        print(f"  [SUCCESS] {name}: prob={prob:.4f} → {label} {nan_check}")
    except Exception as e:
        print(f"  [ERROR] {name}: prediction failed - {e}")

# ─── 5. TEST DATA CHECK ───
print("\n[5] TEST DATA CHECK")
test_root = "./test"
for folder in ["CANCER", "NON CANCER"]:
    fp = os.path.join(test_root, folder)
    if os.path.exists(fp):
        count = len([f for f in os.listdir(fp) if f.lower().endswith(('.jpg','.jpeg','.png'))])
        print(f"  [SUCCESS] {fp}: {count} images")
    else:
        print(f"  [ERROR] {fp}: NOT FOUND")

# ─── 6. ARCHITECTURE IMAGES ───
print("\n[6] PRE-GENERATED ARCHITECTURE IMAGES")
arch_imgs = [
    "./architecture/cnn_model.png",
    "./architecture/resnet50_architecture.png",
    "./architecture/efficientnetb2_model.png",
    "./architecture/vgg19_model.png",
    "./architecture/densenet121_model.png",
]
for f in arch_imgs:
    e = os.path.exists(f)
    print(f"  {'[SUCCESS]' if e else '[ERROR]'} {f}")

# ─── 7. STREAMLIT CONFIG ───
print("\n[7] STREAMLIT CONFIG")
cfg = ".streamlit/config.toml"
if os.path.exists(cfg):
    try:
        with open(cfg) as f:
            config_text = f.read()
            print("  [SUCCESS] config.toml exists:")
            print("     " + "\n     ".join(config_text.splitlines()[:20]))
    except Exception:
        pass
else:
    print("  [ERROR] .streamlit/config.toml missing")

print("\n" + "=" * 60)
print("DIAGNOSTIC COMPLETE")
print("=" * 60)
