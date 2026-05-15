import os
from PIL import Image

def clean_dataset(directory):
    removed = 0
    for root, _, files in os.walk(directory):
        for file in files:
            path = os.path.join(root, file)
            try:
                img = Image.open(path)
                img.verify()
                img.close()
            except Exception as e:
                print(f"Removing invalid image: {path} - {e}")
                try:
                    os.remove(path)
                    removed += 1
                except Exception as e2:
                    print(f"Failed to remove {path}: {e2}")
    print(f"Total invalid images removed: {removed}")

if __name__ == "__main__":
    clean_dataset("datasets/Oral cancer Dataset 2.0")
