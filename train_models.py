import os
import tensorflow as tf
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.applications import resnet50, efficientnet, densenet, vgg19
from tensorflow.keras.applications import ResNet50, EfficientNetB2, DenseNet121, VGG19
from tensorflow.keras.layers import Dense, GlobalAveragePooling2D, Conv2D, MaxPooling2D, Flatten, Dropout, Input
from tensorflow.keras.models import Model, Sequential

DATASET_DIR = "datasets/Oral cancer Dataset 2.0"
EPOCHS = 2
BATCH_SIZE = 32

def create_cnn(input_shape):
    model = Sequential([
        Input(shape=input_shape),
        Conv2D(32, (3, 3), activation='relu'),
        MaxPooling2D((2, 2)),
        Conv2D(64, (3, 3), activation='relu'),
        MaxPooling2D((2, 2)),
        Conv2D(64, (3, 3), activation='relu'),
        Flatten(),
        Dense(64, activation='relu'),
        Dropout(0.5),
        Dense(1, activation='sigmoid')
    ])
    return model

def create_transfer_model(base_model_class, input_shape):
    base_model = base_model_class(weights='imagenet', include_top=False, input_shape=input_shape)
    base_model.trainable = False # Freeze base model
    
    x = base_model.output
    x = GlobalAveragePooling2D()(x)
    x = Dense(128, activation='relu')(x)
    x = Dropout(0.5)(x)
    predictions = Dense(1, activation='sigmoid')(x)
    
    model = Model(inputs=base_model.input, outputs=predictions)
    return model

def cnn_preprocess(x):
    return x / 255.0

MODELS = {
    "CNN":          {"shape": (128, 128, 3), "builder": lambda shape: create_cnn(shape), "target_size": (128, 128), "preprocess": cnn_preprocess},
    "ResNet50":     {"shape": (260, 260, 3), "builder": lambda shape: create_transfer_model(ResNet50, shape), "target_size": (260, 260), "preprocess": resnet50.preprocess_input},
    "EfficientNet": {"shape": (260, 260, 3), "builder": lambda shape: create_transfer_model(EfficientNetB2, shape), "target_size": (260, 260), "preprocess": efficientnet.preprocess_input},
    "DenseNet":     {"shape": (224, 224, 3), "builder": lambda shape: create_transfer_model(DenseNet121, shape), "target_size": (224, 224), "preprocess": densenet.preprocess_input},
    "VGG19":        {"shape": (224, 224, 3), "builder": lambda shape: create_transfer_model(VGG19, shape), "target_size": (224, 224), "preprocess": vgg19.preprocess_input},
}

def train_and_save():
    os.makedirs('architecture', exist_ok=True)
    
    for name, config in MODELS.items():
        print(f"\n" + "="*50)
        print(f"--- Training {name} ---")
        print("="*50)
        target_size = config["target_size"]
        
        train_datagen = ImageDataGenerator(
            preprocessing_function=config["preprocess"],
            rotation_range=10,
            width_shift_range=0.1,
            height_shift_range=0.1,
            horizontal_flip=True,
            validation_split=0.2
        )
        
        train_generator = train_datagen.flow_from_directory(
            DATASET_DIR,
            target_size=target_size,
            batch_size=BATCH_SIZE,
            class_mode='binary',
            subset='training'
        )
        
        val_generator = train_datagen.flow_from_directory(
            DATASET_DIR,
            target_size=target_size,
            batch_size=BATCH_SIZE,
            class_mode='binary',
            subset='validation'
        )
        
        model = config["builder"](config["shape"])
        model.compile(optimizer='adam', loss='binary_crossentropy', metrics=['accuracy'])
        
        print(f"Training {name} for {EPOCHS} epochs...")
        model.fit(
            train_generator,
            epochs=EPOCHS,
            validation_data=val_generator
        )
        
        save_path = f"architecture/{name}.keras"
        model.save(save_path)
        print(f"Saved {name} to {save_path}")

if __name__ == "__main__":
    train_and_save()
