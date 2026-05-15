"""
Simple script to create a demo CNN model for testing.
This creates a functional model file that can be used for testing the app.
"""

try:
    from tensorflow.keras.models import Sequential
    from tensorflow.keras.layers import Conv2D, MaxPooling2D, Flatten, Dense, Dropout
    import os
    
    print("Creating demo CNN model for testing...")
    
    # Create architecture folder if it doesn't exist
    os.makedirs('./architecture', exist_ok=True)
    
    # Create a simple CNN model
    model = Sequential([
        Conv2D(32, (3, 3), activation='relu', input_shape=(128, 128, 3)),
        MaxPooling2D((2, 2)),
        Conv2D(64, (3, 3), activation='relu'),
        MaxPooling2D((2, 2)),
        Conv2D(64, (3, 3), activation='relu'),
        Flatten(),
        Dense(64, activation='relu'),
        Dropout(0.5),
        Dense(1, activation='sigmoid')
    ])
    
    model.compile(optimizer='adam', loss='binary_crossentropy', metrics=['accuracy'])
    
    # Save the model
    model.save('./architecture/CNN.keras')
    print("[SUCCESS] Demo CNN model created successfully!")
    
except Exception as e:
    print(f"Error creating demo model: {e}")
    print("Make sure TensorFlow is installed.")
