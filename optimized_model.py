import pandas as pd
import numpy as np
import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Embedding, LSTM, Dense, Dropout, Bidirectional
from tensorflow.keras.preprocessing.text import Tokenizer
from tensorflow.keras.preprocessing.sequence import pad_sequences
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
import pickle
import re
import os
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class OptimizedSentimentAnalyzer:
    
    
    def __init__(self, max_features=5000, max_length=50):
        self.max_features = max_features  # Reduced from 8000 for speed
        self.max_length = max_length  # Reduced from 80 for speed
        self.tokenizer = None
        self.model = None
        
    def load_and_combine_datasets(self):
        """Load and combine ALL datasets - complete training on full data"""
        datasets = [
            'aggression_parsed_dataset.csv',
            'attack_parsed_dataset.csv', 
            'kaggle_parsed_dataset.csv',
            'toxicity_parsed_dataset.csv',
            'twitter_parsed_dataset.csv',
            'twitter_racism_parsed_dataset.csv',
            'twitter_sexism_parsed_dataset.csv',
            'youtube_parsed_dataset.csv',
            'genz_cyberbullying_parsed_dataset.csv'
        ]
        
        combined_data = []
        
        for dataset_file in datasets:
            if os.path.exists(dataset_file):
                try:
                    df = pd.read_csv(dataset_file)
                    
                   
                    logger.info(f"Loaded {dataset_file}: {len(df)} rows (COMPLETE DATASET)")
                    
                    # Find text and label columns
                    text_cols = [col for col in df.columns if any(keyword in col.lower() 
                                for keyword in ['text', 'comment', 'tweet', 'message', 'content'])]
                    label_cols = [col for col in df.columns if any(keyword in col.lower() 
                                 for keyword in ['label', 'class', 'toxic', 'sentiment', 'target', 'oh_label'])]
                    
                    if text_cols and label_cols:
                        text_col = text_cols[0]
                        label_col = label_cols[0]
                        
                        temp_df = pd.DataFrame({
                            'text': df[text_col].astype(str),
                            'label': df[label_col]
                        })
                        
                        # Better label conversion for accuracy
                        if temp_df['label'].dtype == 'object':
                            # More comprehensive toxic keyword detection
                            def is_toxic(x):
                                x_str = str(x).lower()
                                toxic_indicators = [
                                    'toxic', 'hate', 'offensive', 'attack', 'aggression', 
                                    'harassment', 'threat', 'violence', 'abuse', 'insult',
                                    '1', 'yes', 'true', 'positive'
                                ]
                                return 1 if any(indicator in x_str for indicator in toxic_indicators) else 0
                            
                            temp_df['label'] = temp_df['label'].apply(is_toxic)
                        else:
                            temp_df['label'] = (temp_df['label'] > 0).astype(int)
                        
                        # Keep ALL records - only remove completely empty texts
                        temp_df = temp_df[temp_df['text'].str.len() > 0]
                        
                        logger.info(f"  Added {len(temp_df)} records from {dataset_file}")
                        combined_data.append(temp_df)
                        
                except Exception as e:
                    logger.error(f"Error loading {dataset_file}: {e}")
                    continue
        
        if combined_data:
            final_df = pd.concat(combined_data, ignore_index=True)
            
            # Balance the dataset for better accuracy
            final_df = self._balance_dataset(final_df)
            
            logger.info(f"Final balanced dataset: {len(final_df)} samples")
            logger.info(f"Toxic samples: {final_df['label'].sum()}")
            logger.info(f"Non-toxic samples: {len(final_df) - final_df['label'].sum()}")
            
            return final_df
        else:
            logger.warning("No datasets found, creating high-quality sample data")
            return self._create_high_quality_sample_data()
    
    def _balance_dataset(self, df):
        """Use EVERY SINGLE RECORD - no balancing, no sampling, complete dataset"""
        toxic_samples = df[df['label'] == 1]
        non_toxic_samples = df[df['label'] == 0]
        
        logger.info(f"Training on EVERY SINGLE RECORD:")
        logger.info(f"  Total toxic samples: {len(toxic_samples)}")
        logger.info(f"  Total non-toxic samples: {len(non_toxic_samples)}")
        logger.info(f"  TOTAL DATASET SIZE: {len(df)} records")
        logger.info(f"  NO SAMPLING - Using complete dataset")
        
        # Return ALL data - no balancing, no sampling
        # Shuffle for better training
        return df.sample(frac=1, random_state=42).reset_index(drop=True)
    
    def _create_high_quality_sample_data(self):
        """Create high-quality sample data with clear patterns"""
        toxic_samples = [
            "You are stupid and worthless", "I hate you so much", "Kill yourself now",
            "You're an idiot moron", "This is garbage trash", "Shut up loser",
            "You suck at everything", "Go die in hell", "Pathetic waste of space",
            "Ugly fat pig", "Retarded piece of shit", "I hope you suffer",
            "You're disgusting", "Worst person ever", "Complete failure",
            "Nobody likes you", "You're a joke", "Absolutely terrible",
            "Hate this crap", "Stupid dumb content", "Worthless garbage post"
        ] * 100
        
        positive_samples = [
            "I love this amazing post", "Great work keep it up", "This is wonderful content",
            "Beautiful and inspiring", "Thank you for sharing", "Excellent job well done",
            "Amazing creativity here", "Love the positive message", "Fantastic work",
            "Brilliant and thoughtful", "Really appreciate this", "Outstanding quality",
            "Perfect execution", "Wonderful to see", "Great contribution",
            "Love the effort", "Nice work friend", "Appreciate the content",
            "Good job everyone", "Thanks for posting", "Helpful and useful"
        ] * 100
        
        all_texts = toxic_samples + positive_samples
        all_labels = [1] * len(toxic_samples) + [0] * len(positive_samples)
        
        return pd.DataFrame({'text': all_texts, 'label': all_labels})
    
    def preprocess_text(self, text):
        """Enhanced text preprocessing for better accuracy"""
        text = str(text).lower()
        
        # Keep important punctuation that might indicate sentiment
        text = re.sub(r'[^\w\s!?.]', ' ', text)
        
        # Normalize repeated characters (e.g., "sooooo" -> "soo")
        text = re.sub(r'(.)\1{2,}', r'\1\1', text)
        
        # Remove extra whitespace
        text = ' '.join(text.split())
        
        return text
    
    def prepare_data(self, df):
        """Enhanced data preparation"""
        df['text'] = df['text'].apply(self.preprocess_text)
        df = df[df['text'].str.len() > 3]  # Remove very short texts
        
        # Enhanced tokenizer settings
        self.tokenizer = Tokenizer(
            num_words=self.max_features, 
            oov_token='<OOV>',
            filters='!"#$%&()*+,-./:;<=>?@[\\]^_`{|}~\t\n'
        )
        self.tokenizer.fit_on_texts(df['text'])
        
        sequences = self.tokenizer.texts_to_sequences(df['text'])
        X = pad_sequences(sequences, maxlen=self.max_length, padding='post', truncating='post')
        y = df['label'].values
        
        return X, y
    
    def build_optimized_model(self):
        """Build FASTER optimized model with reduced complexity"""
        model = Sequential([
            Embedding(self.max_features, 64, input_length=self.max_length),  # Reduced from 128
            Bidirectional(LSTM(32, dropout=0.3, recurrent_dropout=0.3)),  # Single LSTM layer
            Dense(32, activation='relu'),
            Dropout(0.4),
            Dense(1, activation='sigmoid')
        ])
        
        # Use a lower learning rate for better convergence
        optimizer = tf.keras.optimizers.Adam(learning_rate=0.001)
        
        model.compile(
            optimizer=optimizer,
            loss='binary_crossentropy',
            metrics=['accuracy']
        )
        
        return model
    
    def train_model(self, X, y, validation_split=0.2, epochs=20, batch_size=256):
        """Train on COMPLETE dataset with FASTER epochs using larger batch size"""
        X_train, X_val, y_train, y_val = train_test_split(
            X, y, test_size=validation_split, random_state=42, stratify=y
        )
        
        logger.info(f"Training samples: {len(X_train)}, Validation samples: {len(X_val)}")
        logger.info(f"Using batch size: {batch_size} for faster training")
        
        self.model = self.build_optimized_model()
        
        # Callbacks for better training
        callbacks = [
            tf.keras.callbacks.EarlyStopping(
                monitor='val_accuracy',
                patience=3,
                restore_best_weights=True
            ),
            tf.keras.callbacks.ReduceLROnPlateau(
                monitor='val_accuracy',
                factor=0.5,
                patience=2,
                min_lr=0.0001
            )
        ]
        
        # Train model with larger batch size for speed
        history = self.model.fit(
            X_train, y_train,
            validation_data=(X_val, y_val),
            epochs=epochs,
            batch_size=batch_size,
            callbacks=callbacks,
            verbose=1
        )
        
        # Evaluate
        val_predictions = (self.model.predict(X_val) > 0.5).astype(int)
        accuracy = accuracy_score(y_val, val_predictions)
        
        logger.info(f"Validation Accuracy: {accuracy:.4f} ({accuracy*100:.2f}%)")
        
        
        # Lower learning rate for fine-tuning
        self.model.compile(
            optimizer=tf.keras.optimizers.Adam(learning_rate=0.0005),
            loss='binary_crossentropy',
            metrics=['accuracy']
        )
        
        # Additional training
        self.model.fit(
            X_train, y_train,
            validation_data=(X_val, y_val),
            epochs=5,
            batch_size=32,  # Smaller batch size for fine-tuning
            verbose=1
        )
        
        val_predictions = (self.model.predict(X_val) > 0.5).astype(int)
        accuracy = accuracy_score(y_val, val_predictions)
        logger.info(f"Fine-tuned Accuracy: {accuracy:.4f} ({accuracy*100:.2f}%)")
        
        return history, accuracy
    
    def save_model(self, model_path='optimized_model.h5', tokenizer_path='optimized_tokenizer.pkl'):
        """Save the optimized model"""
        if self.model:
            self.model.save(model_path)
            logger.info(f"Model saved to {model_path}")
        
        if self.tokenizer:
            with open(tokenizer_path, 'wb') as f:
                pickle.dump(self.tokenizer, f)
            logger.info(f"Tokenizer saved to {tokenizer_path}")
    
    def load_model(self, model_path='optimized_model.h5', tokenizer_path='optimized_tokenizer.pkl'):
        """Load the optimized model"""
        try:
            self.model = tf.keras.models.load_model(model_path)
            logger.info(f"Model loaded from {model_path}")
            
            with open(tokenizer_path, 'rb') as f:
                self.tokenizer = pickle.load(f)
            logger.info(f"Tokenizer loaded from {tokenizer_path}")
            
            return True
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            return False
    
    def predict_sentiment(self, text):
        """Predict sentiment with high accuracy"""
        if not self.model or not self.tokenizer:
            logger.error("Model or tokenizer not loaded")
            return 0.0, 'neutral'
        
        try:
            cleaned_text = self.preprocess_text(text)
            sequence = self.tokenizer.texts_to_sequences([cleaned_text])
            padded_sequence = pad_sequences(sequence, maxlen=self.max_length, padding='post', truncating='post')
            
            prediction = self.model.predict(padded_sequence, verbose=0)[0][0]
            
            # Strict binary classification - NO NEUTRAL
            if prediction > 0.5:
                sentiment = 'negative'
            else:
                sentiment = 'positive'
            
            return float(prediction), sentiment
            
        except Exception as e:
            logger.error(f"Error in prediction: {e}")
            return 0.0, 'neutral'

def train_optimized_model():
    """Train the optimized sentiment model on EVERY SINGLE RECORD"""
    print("🎯 Training Model on EVERY SINGLE RECORD (FAST MODE)")
    print("=" * 60)
    print("📋 Training Strategy:")
    print("   • Loading ALL 9 datasets completely")
    print("   • NO sampling - using every single record")
    print("   • NO balancing - training on complete data")
    print("   • Optimized: Batch size 256, 15 epochs, faster model")
    print("   • This will take 5-8 minutes (optimized for speed)")
    print("=" * 60)
    
    analyzer = OptimizedSentimentAnalyzer()
    
    # Load data
    print("\n📊 Loading EVERY RECORD from all datasets...")
    df = analyzer.load_and_combine_datasets()
    print(f"✅ Loaded {len(df)} TOTAL records (complete dataset)")
    print(f"   Toxic: {df['label'].sum()} | Non-toxic: {len(df) - df['label'].sum()}")
    
    # Prepare data
    print("\n🔧 Preparing EVERY RECORD with enhanced preprocessing...")
    X, y = analyzer.prepare_data(df)
    print(f"✅ Prepared {len(X)} samples (100% of dataset)")
    print(f"   Training on EVERY SINGLE RECORD - no data left out")
    
    # Train model
    print("\n🚀 Training model on COMPLETE dataset (15 epochs, fast mode)...")
    print("   Using all records with optimized batch size for speed...")
    history, accuracy = analyzer.train_model(X, y, epochs=15, batch_size=256)
    
    # Save model
    print("💾 Saving optimized model...")
    analyzer.save_model()
    
    print(f"\n✅ Optimized model training completed!")
    print(f"🎯 Final accuracy: {accuracy:.2%}")
    
    
    print(f"⚠️  Model accuracy is {accuracy:.2%} - may need more training data")
    
    print(f"💾 Model saved as 'optimized_model.h5'")
    
    return analyzer, accuracy

if __name__ == "__main__":
    train_optimized_model()