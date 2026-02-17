"""
Churn Prediction Model Module
------------------------------
Production-ready module for customer churn prediction.
Supports multiple algorithms and comprehensive preprocessing pipeline.

This module provides:
- Data loading (synthetic or from CSV)
- Feature engineering and preprocessing
- Model training with multiple algorithms
- Model evaluation and metrics
- Prediction pipeline
- Artifact serialization
"""

import pandas as pd
import numpy as np
import warnings
from typing import Tuple, Dict, Optional, Any
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, confusion_matrix, classification_report
)
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.svm import SVC
from sklearn.neighbors import KNeighborsClassifier
import joblib
import json
import os
from datetime import datetime

# Suppress warnings
warnings.filterwarnings("ignore", category=DeprecationWarning)
warnings.filterwarnings("ignore", category=FutureWarning)
warnings.filterwarnings("ignore", category=UserWarning)


class ChurnPredictor:
    """
    Comprehensive churn prediction system with multiple model support.
    """
    
    def __init__(self, model_type: str = 'random_forest', random_state: int = 42):
        """
        Initialize the churn predictor.
        
        Args:
            model_type: Type of model to use ('random_forest', 'gradient_boosting', 
                       'logistic_regression', 'decision_tree', 'svm', 'knn')
            random_state: Random seed for reproducibility
        """
        self.model_type = model_type
        self.random_state = random_state
        self.model = None
        self.scaler = StandardScaler()
        self.encoders = {}
        self.feature_names = []
        self.categorical_features = []
        self.numerical_features = []
        self.metadata = {}
        
    def generate_synthetic_data(self, n_samples: int = 5000) -> pd.DataFrame:
        """
        Generate synthetic customer churn data for training.
        
        Args:
            n_samples: Number of samples to generate
            
        Returns:
            DataFrame with synthetic customer data
        """
        print(f"Generating {n_samples} synthetic customer records...")
        np.random.seed(self.random_state)
        
        # Numerical features
        tenure = np.random.randint(0, 73, n_samples)
        monthly_charges = np.random.uniform(18.0, 120.0, n_samples)
        total_charges = tenure * monthly_charges + np.random.normal(0, 100, n_samples)
        total_charges = np.maximum(total_charges, monthly_charges)
        
        # Categorical features
        contract = np.random.choice(
            ['Month-to-month', 'One year', 'Two year'], 
            n_samples, p=[0.55, 0.25, 0.20]
        )
        internet_service = np.random.choice(
            ['DSL', 'Fiber optic', 'No'], 
            n_samples, p=[0.35, 0.45, 0.20]
        )
        payment_method = np.random.choice(
            ['Electronic check', 'Mailed check', 'Bank transfer (automatic)', 
             'Credit card (automatic)'],
            n_samples, p=[0.35, 0.20, 0.25, 0.20]
        )
        paperless_billing = np.random.choice(['Yes', 'No'], n_samples, p=[0.6, 0.4])
        partner = np.random.choice(['Yes', 'No'], n_samples, p=[0.48, 0.52])
        dependents = np.random.choice(['Yes', 'No'], n_samples, p=[0.30, 0.70])
        
        # Create DataFrame
        data = pd.DataFrame({
            'tenure': tenure,
            'monthly_charges': monthly_charges,
            'total_charges': total_charges,
            'contract': contract,
            'internet_service': internet_service,
            'payment_method': payment_method,
            'paperless_billing': paperless_billing,
            'partner': partner,
            'dependents': dependents
        })
        
        # Generate churn target based on realistic patterns
        churn_probability = 0.5
        churn_probability -= (tenure / 72) * 0.4
        churn_probability += np.where(contract == 'Month-to-month', 0.3, 0)
        churn_probability -= np.where(contract == 'Two year', 0.25, 0)
        churn_probability += np.where(payment_method == 'Electronic check', 0.15, 0)
        churn_probability += np.where(internet_service == 'Fiber optic', 0.1, 0)
        churn_probability += (monthly_charges / 120) * 0.2
        churn_probability -= np.where(partner == 'Yes', 0.1, 0)
        churn_probability -= np.where(dependents == 'Yes', 0.1, 0)
        churn_probability = np.clip(churn_probability, 0.05, 0.95)
        
        data['churn'] = (np.random.random(n_samples) < churn_probability).astype(int)
        
        print(f"[OK] Generated {n_samples} records")
        print(f"  Churn rate: {data['churn'].mean()*100:.1f}%")
        
        return data
    
    def load_data(self, file_path: Optional[str] = None, n_samples: int = 5000) -> pd.DataFrame:
        """
        Load data from CSV or generate synthetic data.
        
        Args:
            file_path: Path to CSV file (optional)
            n_samples: Number of synthetic samples if no file provided
            
        Returns:
            DataFrame with customer data
        """
        if file_path and os.path.exists(file_path):
            print(f"Loading data from {file_path}...")
            data = pd.read_csv(file_path)
            print(f"[OK] Loaded {len(data)} records")
            return data
        else:
            return self.generate_synthetic_data(n_samples)
    
    def preprocess_data(
        self, 
        data: pd.DataFrame, 
        fit: bool = True
    ) -> Tuple[pd.DataFrame, pd.Series]:
        """
        Preprocess the data: handle missing values, encode categoricals, scale numericals.
        
        Args:
            data: Raw data
            fit: Whether to fit encoders/scalers (True for training, False for prediction)
            
        Returns:
            Tuple of (features, target)
        """
        print(f"\nPreprocessing data... (fit={fit})")
        df = data.copy()
        
        # Handle missing values
        if df.isnull().any().any():
            print("  Handling missing values...")
            df['total_charges'] = pd.to_numeric(df['total_charges'], errors='coerce')
            df['total_charges'].fillna(df['monthly_charges'], inplace=True)
        
        # Separate features and target
        if 'churn' in df.columns:
            y = df['churn']
            X = df.drop('churn', axis=1)
        else:
            y = None
            X = df
        
        # Identify feature types
        if fit:
            self.categorical_features = [
                'contract', 'internet_service', 'payment_method', 
                'paperless_billing', 'partner', 'dependents'
            ]
            self.numerical_features = ['tenure', 'monthly_charges', 'total_charges']
            self.feature_names = self.numerical_features + self.categorical_features
        
        # Encode categorical variables
        for col in self.categorical_features:
            if col in X.columns:
                if fit:
                    le = LabelEncoder()
                    X[col] = le.fit_transform(X[col].astype(str))
                    self.encoders[col] = le
                else:
                    if col in self.encoders:
                        X[col] = self.encoders[col].transform(X[col].astype(str))
        
        if fit:
            print(f"  Encoded {len(self.categorical_features)} categorical features")
        
        # Scale numerical features
        if fit:
            X[self.numerical_features] = self.scaler.fit_transform(X[self.numerical_features])
            print(f"  Scaled {len(self.numerical_features)} numerical features")
        else:
            X[self.numerical_features] = self.scaler.transform(X[self.numerical_features])
        
        return X, y
    
    def create_model(self) -> Any:
        """
        Create model based on specified type.
        
        Returns:
            Initialized model
        """
        models = {
            'random_forest': RandomForestClassifier(
                n_estimators=100,
                max_depth=10,
                min_samples_split=20,
                min_samples_leaf=10,
                random_state=self.random_state,
                n_jobs=-1
            ),
            'gradient_boosting': GradientBoostingClassifier(
                n_estimators=100,
                learning_rate=0.1,
                max_depth=5,
                random_state=self.random_state
            ),
            'logistic_regression': LogisticRegression(
                max_iter=1000,
                random_state=self.random_state
            ),
            'decision_tree': DecisionTreeClassifier(
                max_depth=10,
                random_state=self.random_state
            ),
            'svm': SVC(
                kernel='rbf',
                probability=True,
                random_state=self.random_state
            ),
            'knn': KNeighborsClassifier(
                n_neighbors=5
            )
        }
        
        return models.get(self.model_type, models['random_forest'])
    
    def train(self, X_train: pd.DataFrame, y_train: pd.Series) -> None:
        """
        Train the churn prediction model.
        
        Args:
            X_train: Training features
            y_train: Training target
        """
        print(f"\nTraining {self.model_type} model...")
        
        self.model = self.create_model()
        self.model.fit(X_train, y_train)
        
        print("[OK] Model training complete")
    
    def evaluate(
        self, 
        X_test: pd.DataFrame, 
        y_test: pd.Series
    ) -> Dict[str, float]:
        """
        Evaluate the trained model.
        
        Args:
            X_test: Test features
            y_test: Test target
            
        Returns:
            Dictionary of evaluation metrics
        """
        print("\nEvaluating model...")
        
        y_pred = self.model.predict(X_test)
        y_pred_proba = self.model.predict_proba(X_test)[:, 1]
        
        metrics = {
            'accuracy': accuracy_score(y_test, y_pred),
            'precision': precision_score(y_test, y_pred, zero_division=0),
            'recall': recall_score(y_test, y_pred, zero_division=0),
            'f1_score': f1_score(y_test, y_pred, zero_division=0),
            'roc_auc': roc_auc_score(y_test, y_pred_proba)
        }
        
        print(f"  Accuracy:  {metrics['accuracy']:.4f}")
        print(f"  Precision: {metrics['precision']:.4f}")
        print(f"  Recall:    {metrics['recall']:.4f}")
        print(f"  F1 Score:  {metrics['f1_score']:.4f}")
        print(f"  ROC AUC:   {metrics['roc_auc']:.4f}")
        
        # Store metrics
        self.metadata['metrics'] = metrics
        self.metadata['confusion_matrix'] = confusion_matrix(y_test, y_pred).tolist()
        
        return metrics
    
    def predict(self, data: pd.DataFrame) -> np.ndarray:
        """
        Make predictions on new data.
        
        Args:
            data: Customer data
            
        Returns:
            Array of predictions (0 = no churn, 1 = churn)
        """
        X, _ = self.preprocess_data(data, fit=False)
        return self.model.predict(X)
    
    def predict_proba(self, data: pd.DataFrame) -> np.ndarray:
        """
        Get churn probabilities for new data.
        
        Args:
            data: Customer data
            
        Returns:
            Array of probabilities [no_churn_prob, churn_prob]
        """
        X, _ = self.preprocess_data(data, fit=False)
        return self.model.predict_proba(X)
    
    def save_artifacts(self, output_dir: str = 'model') -> None:
        """
        Save model, scaler, encoders, and metadata.
        
        Args:
            output_dir: Directory to save artifacts
        """
        print(f"\nSaving model artifacts to {output_dir}/...")
        
        os.makedirs(output_dir, exist_ok=True)
        
        # Save model
        joblib.dump(self.model, f'{output_dir}/churn_model.pkl', compress=3)
        print("  [OK] Saved churn_model.pkl")
        
        # Save scaler
        joblib.dump(self.scaler, f'{output_dir}/scaler.pkl', compress=3)
        print("  [OK] Saved scaler.pkl")
        
        # Save encoders
        joblib.dump(self.encoders, f'{output_dir}/encoders.pkl', compress=3)
        print("  [OK] Saved encoders.pkl")
        
        # Prepare metadata
        metadata = {
            'model_type': self.model_type,
            'training_date': datetime.now().isoformat(),
            'features': self.feature_names,
            'categorical_features': self.categorical_features,
            'numerical_features': self.numerical_features,
            'n_estimators': getattr(self.model, 'n_estimators', None),
            'max_depth': getattr(self.model, 'max_depth', None),
            'metrics': self.metadata.get('metrics', {})
        }
        
        # Convert numpy types to native Python types
        for key, value in metadata['metrics'].items():
            if hasattr(value, 'item'):
                metadata['metrics'][key] = float(value)
        
        with open(f'{output_dir}/metadata.json', 'w') as f:
            json.dump(metadata, f, indent=2)
        print("  [OK] Saved metadata.json")
        
        print("\n[SUCCESS] All artifacts saved successfully!")
    
    def load_artifacts(self, model_dir: str = 'model') -> None:
        """
        Load saved model artifacts.
        
        Args:
            model_dir: Directory containing saved artifacts
        """
        print(f"Loading model artifacts from {model_dir}/...")
        
        self.model = joblib.load(f'{model_dir}/churn_model.pkl')
        print("  [OK] Loaded churn_model.pkl")
        
        self.scaler = joblib.load(f'{model_dir}/scaler.pkl')
        print("  [OK] Loaded scaler.pkl")
        
        self.encoders = joblib.load(f'{model_dir}/encoders.pkl')
        print("  [OK] Loaded encoders.pkl")
        
        if os.path.exists(f'{model_dir}/metadata.json'):
            with open(f'{model_dir}/metadata.json', 'r') as f:
                self.metadata = json.load(f)
            self.feature_names = self.metadata.get('features', [])
            self.categorical_features = self.metadata.get('categorical_features', [])
            self.numerical_features = self.metadata.get('numerical_features', [])
            print("  [OK] Loaded metadata.json")
        
        print("[SUCCESS] All artifacts loaded successfully!")


# Standalone functions for backward compatibility
def generate_synthetic_data(n_samples: int = 5000) -> pd.DataFrame:
    """Generate synthetic customer churn data."""
    predictor = ChurnPredictor()
    return predictor.generate_synthetic_data(n_samples)


def preprocess_data(data: pd.DataFrame) -> Tuple:
    """
    Preprocess data and split into train/test sets.
    
    Returns:
        Tuple of (X_train, X_test, y_train, y_test, scaler, encoders)
    """
    predictor = ChurnPredictor()
    
    # Separate features and target
    X = data.drop('churn', axis=1)
    y = data['churn']
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    print(f"\nSplitting data...")
    print(f"  Train set: {len(X_train)} samples")
    print(f"  Test set: {len(X_test)} samples")
    
    # Fit preprocessing on training data
    X_train_processed, _ = predictor.preprocess_data(
        pd.concat([X_train, y_train], axis=1), fit=True
    )
    
    # Transform test data
    X_test_processed, _ = predictor.preprocess_data(
        pd.concat([X_test, y_test], axis=1), fit=False
    )
    
    return X_train_processed, X_test_processed, y_train, y_test, predictor.scaler, predictor.encoders


def train_model(X_train: pd.DataFrame, y_train: pd.Series, model_type: str = 'random_forest'):
    """Train a churn prediction model."""
    predictor = ChurnPredictor(model_type=model_type)
    predictor.train(X_train, y_train)
    return predictor.model


def evaluate_model(model, X_test: pd.DataFrame, y_test: pd.Series) -> Dict[str, float]:
    """Evaluate the trained model."""
    predictor = ChurnPredictor()
    predictor.model = model
    return predictor.evaluate(X_test, y_test)


def save_artifacts(model, scaler, encoders, metrics, output_dir: str = 'model'):
    """Save model artifacts."""
    predictor = ChurnPredictor()
    predictor.model = model
    predictor.scaler = scaler
    predictor.encoders = encoders
    predictor.metadata['metrics'] = metrics
    predictor.save_artifacts(output_dir)


if __name__ == "__main__":
    """
    Example usage and testing.
    """
    print("=" * 70)
    print("CHURN PREDICTION MODEL - EXAMPLE USAGE")
    print("=" * 70)
    
    # Initialize predictor
    predictor = ChurnPredictor(model_type='random_forest')
    
    # Load/generate data
    data = predictor.load_data(n_samples=5000)
    
    # Split and preprocess
    X = data.drop('churn', axis=1)
    y = data['churn']
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    # Preprocess
    X_train_processed, _ = predictor.preprocess_data(
        pd.concat([X_train, y_train], axis=1), fit=True
    )
    X_test_processed, _ = predictor.preprocess_data(
        pd.concat([X_test, y_test], axis=1), fit=False
    )
    
    # Train
    predictor.train(X_train_processed, y_train)
    
    # Evaluate
    metrics = predictor.evaluate(X_test_processed, y_test)
    
    # Save
    predictor.save_artifacts()
    
    print("\n" + "=" * 70)
    print("EXAMPLE COMPLETE!")
    print("=" * 70)
