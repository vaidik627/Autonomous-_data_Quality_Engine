"""
Autoencoder-based Anomaly Detector
Uses deep learning autoencoder for complex pattern anomaly detection
"""

import numpy as np
import pandas as pd
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers
from sklearn.preprocessing import StandardScaler
from typing import List, Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)

class AutoencoderDetector:
    """
    Autoencoder-based anomaly detector
    Learns to reconstruct normal patterns; high reconstruction error indicates anomaly
    """
    
    def __init__(self, encoding_dim: int = 8, threshold_percentile: float = 95.0):
        """
        Initialize Autoencoder detector
        
        Args:
            encoding_dim: Dimension of encoded representation
            threshold_percentile: Percentile for anomaly threshold
        """
        self.encoding_dim = encoding_dim
        self.threshold_percentile = threshold_percentile
        self.model = None
        self.scaler = StandardScaler()
        self.threshold = None
        self.is_trained = False
        self.feature_names = []
        self.input_dim = None
        
    def _build_model(self, input_dim: int):
        """
        Build autoencoder architecture
        
        Args:
            input_dim: Number of input features
        """
        # Encoder
        encoder_input = layers.Input(shape=(input_dim,))
        encoded = layers.Dense(32, activation='relu')(encoder_input)
        encoded = layers.Dense(16, activation='relu')(encoded)
        encoded = layers.Dense(self.encoding_dim, activation='relu')(encoded)
        
        # Decoder
        decoded = layers.Dense(16, activation='relu')(encoded)
        decoded = layers.Dense(32, activation='relu')(decoded)
        decoded = layers.Dense(input_dim, activation='linear')(decoded)
        
        # Autoencoder model
        autoencoder = keras.Model(encoder_input, decoded)
        autoencoder.compile(
            optimizer='adam',
            loss='mse',
            metrics=['mae']
        )
        
        return autoencoder
    
    def train(self, 
              data: List[Dict[str, Any]], 
              column_name: Optional[str] = None,
              epochs: int = 50,
              batch_size: int = 32,
              validation_split: float = 0.2):
        """
        Train autoencoder on normal data
        
        Args:
            data: Training data (should be mostly normal)
            column_name: Specific column to train on
            epochs: Number of training epochs
            batch_size: Batch size for training
            validation_split: Fraction of data for validation
        """
        try:
            logger.info("Training Autoencoder model...")
            
            # Convert to DataFrame
            df = pd.DataFrame(data)
            
            # Select numeric columns
            if column_name:
                if column_name not in df.columns:
                    raise ValueError(f"Column {column_name} not found in data")
                X = df[[column_name]].select_dtypes(include=[np.number])
            else:
                X = df.select_dtypes(include=[np.number])
            
            if X.empty:
                raise ValueError("No numeric columns found for training")
            
            self.feature_names = X.columns.tolist()
            self.input_dim = len(self.feature_names)
            
            # Handle missing values
            X = X.fillna(X.mean())
            
            # Scale features
            X_scaled = self.scaler.fit_transform(X)
            
            # Build model
            self.model = self._build_model(self.input_dim)
            
            # Train model
            history = self.model.fit(
                X_scaled, X_scaled,
                epochs=epochs,
                batch_size=batch_size,
                validation_split=validation_split,
                verbose=0,
                callbacks=[
                    keras.callbacks.EarlyStopping(
                        monitor='val_loss',
                        patience=5,
                        restore_best_weights=True
                    )
                ]
            )
            
            # Calculate reconstruction errors on training data
            reconstructions = self.model.predict(X_scaled, verbose=0)
            reconstruction_errors = np.mean(np.square(X_scaled - reconstructions), axis=1)
            
            # Set threshold at specified percentile
            self.threshold = np.percentile(reconstruction_errors, self.threshold_percentile)
            
            self.is_trained = True
            
            logger.info(f"Autoencoder trained on {len(X)} samples, {self.input_dim} features")
            logger.info(f"Final loss: {history.history['loss'][-1]:.4f}")
            logger.info(f"Anomaly threshold: {self.threshold:.4f}")
            
        except Exception as e:
            logger.error(f"Error training Autoencoder: {str(e)}")
            raise
    
    def detect(self,
               data: List[Dict[str, Any]],
               column_name: Optional[str] = None,
               threshold: Optional[float] = None) -> Dict[str, Any]:
        """
        Detect anomalies using reconstruction error
        
        Args:
            data: Data to check for anomalies
            column_name: Specific column to check
            threshold: Custom threshold (uses trained threshold if None)
            
        Returns:
            Dictionary with anomaly detection results
        """
        try:
            # Auto-train if not trained
            if not self.is_trained:
                logger.info("Model not trained, training on provided data...")
                self.train(data, column_name)
            
            # Convert to DataFrame
            df = pd.DataFrame(data)
            
            # Select numeric columns
            if column_name:
                if column_name not in df.columns:
                    raise ValueError(f"Column {column_name} not found in data")
                X = df[[column_name]].select_dtypes(include=[np.number])
            else:
                X = df.select_dtypes(include=[np.number])
            
            if X.empty:
                raise ValueError("No numeric columns found for detection")
            
            # Use only features that were in training
            X = X[self.feature_names]
            
            # Handle missing values
            X = X.fillna(X.mean())
            
            # Scale features
            X_scaled = self.scaler.transform(X)
            
            # Get reconstructions
            reconstructions = self.model.predict(X_scaled, verbose=0)
            
            # Calculate reconstruction errors
            reconstruction_errors = np.mean(np.square(X_scaled - reconstructions), axis=1)
            
            # Use custom threshold or trained threshold
            detection_threshold = threshold if threshold is not None else self.threshold
            
            # Find anomalies
            anomaly_mask = reconstruction_errors > detection_threshold
            anomaly_indices = np.where(anomaly_mask)[0].tolist()
            anomaly_scores = reconstruction_errors[anomaly_mask].tolist()
            
            # Calculate statistics
            anomaly_count = len(anomaly_indices)
            anomaly_percentage = (anomaly_count / len(data)) * 100 if len(data) > 0 else 0
            
            logger.info(f"Detected {anomaly_count} anomalies ({anomaly_percentage:.2f}%)")
            
            return {
                'anomaly_count': anomaly_count,
                'anomaly_percentage': anomaly_percentage,
                'anomaly_indices': anomaly_indices,
                'anomaly_scores': anomaly_scores,
                'all_scores': reconstruction_errors.tolist(),
                'threshold': float(detection_threshold)
            }
            
        except Exception as e:
            logger.error(f"Error detecting anomalies: {str(e)}")
            raise
    
    def save_model(self, filepath: str):
        """Save trained model to disk"""
        if not self.is_trained:
            raise ValueError("Model not trained yet")
        
        # Save Keras model
        self.model.save(f"{filepath}_autoencoder.h5")
        
        # Save scaler and metadata
        import joblib
        metadata = {
            'scaler': self.scaler,
            'feature_names': self.feature_names,
            'threshold': self.threshold,
            'encoding_dim': self.encoding_dim,
            'input_dim': self.input_dim
        }
        joblib.dump(metadata, f"{filepath}_metadata.pkl")
        
        logger.info(f"Model saved to {filepath}")
    
    def load_model(self, filepath: str):
        """Load trained model from disk"""
        import joblib
        
        # Load Keras model
        self.model = keras.models.load_model(f"{filepath}_autoencoder.h5")
        
        # Load scaler and metadata
        metadata = joblib.load(f"{filepath}_metadata.pkl")
        self.scaler = metadata['scaler']
        self.feature_names = metadata['feature_names']
        self.threshold = metadata['threshold']
        self.encoding_dim = metadata['encoding_dim']
        self.input_dim = metadata['input_dim']
        self.is_trained = True
        
        logger.info(f"Model loaded from {filepath}")
