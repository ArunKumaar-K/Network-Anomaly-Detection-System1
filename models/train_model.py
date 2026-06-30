import pandas as pd
import numpy as np
from sklearn.preprocessing import MinMaxScaler
from sklearn.model_selection import train_test_split
from tensorflow.keras.models import Model
from tensorflow.keras.layers import Input, Dense, LSTM, Conv1D, MaxPooling1D, Flatten, concatenate, Reshape
from tensorflow.keras.callbacks import EarlyStopping
import joblib

# Load dataset
data = pd.read_csv('data/a.csv')

# Clean column names by stripping extra spaces
data.columns = data.columns.str.strip()

# Verify the column names
print("Columns in dataset:", data.columns)

# Split features and labels
X = data.drop(columns=["Label"])
y = data["Label"].apply(lambda x: 0 if x == "normal" else 1)  # 0: normal, 1: anomaly

# Normalize input features
scaler = MinMaxScaler()
X_scaled = scaler.fit_transform(X)
joblib.dump(scaler, "models/scaler.save")

# Reshape input for LSTM and CNN
X_scaled_reshaped = X_scaled.reshape(X_scaled.shape[0], X_scaled.shape[1], 1)

# Split into training and testing sets
X_train, X_test, y_train, y_test = train_test_split(X_scaled_reshaped, y, test_size=0.2, random_state=42)

# Define input shape
input_layer = Input(shape=(X_scaled.shape[1], 1))

# LSTM branch
lstm = LSTM(64, return_sequences=True)(input_layer)
lstm = Flatten()(lstm)

# CNN branch
cnn = Conv1D(32, kernel_size=2, activation='relu')(input_layer)
cnn = MaxPooling1D(pool_size=2)(cnn)
cnn = Flatten()(cnn)

# Autoencoder branch (simplified)
ae = Reshape((X_scaled.shape[1],))(input_layer)
ae = Dense(32, activation='relu')(ae)
ae = Dense(X_scaled.shape[1], activation='relu')(ae)

# Concatenate all
merged = concatenate([lstm, cnn, ae])
output = Dense(1, activation='sigmoid')(merged)

model = Model(inputs=input_layer, outputs=output)
model.compile(optimizer='adam', loss='binary_crossentropy', metrics=['accuracy'])

# Train model
early_stop = EarlyStopping(monitor='val_loss', patience=3)
model.fit(X_train, y_train, epochs=20, batch_size=8, validation_data=(X_test, y_test), callbacks=[early_stop])

# Save model
model.save("models/hybrid_model.h5")
print("[+] Model trained and saved as models/hybrid_model.h5")
