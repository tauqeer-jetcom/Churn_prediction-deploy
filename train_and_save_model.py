"""
Churn Prediction Model Training Script
---------------------------------------
This script uses the churn_prediction module to train a model and save artifacts.
Provides a simple CLI-style interface for model training.
"""

import sys
import os
from sklearn.model_selection import train_test_split

# Add model directory to path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from model.churn_prediction import ChurnPredictor


def main():
    """Main execution function."""
    print("=" * 70)
    print("CHURN PREDICTION MODEL TRAINING")
    print("=" * 70)
    
    # Initialize predictor with Random Forest (compatible with current deployment)
    predictor = ChurnPredictor(model_type='random_forest', random_state=42)
    
    # Load/generate data
    print("\n[1/5] Loading Data")
    print("-" * 70)
    # You can specify a CSV file path here if you have real data:
    # data = predictor.load_data(file_path='data/churn_data.csv')
    data = predictor.load_data(n_samples=5000)
    
    # Split into train/test
    print("\n[2/5] Splitting Data")
    print("-" * 70)
    X = data.drop('churn', axis=1)
    y = data['churn']
    
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    print(f"  Train set: {len(X_train)} samples")
    print(f"  Test set: {len(X_test)} samples")
    print(f"  Churn rate (train): {y_train.mean()*100:.1f}%")
    print(f"  Churn rate (test): {y_test.mean()*100:.1f}%")
    
    # Preprocess
    print("\n[3/5] Preprocessing")
    print("-" * 70)
    import pandas as pd
    X_train_processed, _ = predictor.preprocess_data(
        pd.concat([X_train, y_train], axis=1), fit=True
    )
    X_test_processed, _ = predictor.preprocess_data(
        pd.concat([X_test, y_test], axis=1), fit=False
    )
    
    # Train
    print("\n[4/5] Training Model")
    print("-" * 70)
    predictor.train(X_train_processed, y_train)
    
    # Evaluate
    print("\n[5/5] Evaluating Model")
    print("-" * 70)
    metrics = predictor.evaluate(X_test_processed, y_test)
    
    # Save artifacts
    print("\n" + "=" * 70)
    print("SAVING ARTIFACTS")
    print("=" * 70)
    predictor.save_artifacts(output_dir='model')
    
    # Summary
    print("\n" + "=" * 70)
    print("TRAINING COMPLETE!")
    print("=" * 70)
    print("\n[MODEL PERFORMANCE]")
    print(f"   Accuracy:  {metrics['accuracy']:.2%}")
    print(f"   Precision: {metrics['precision']:.2%}")
    print(f"   Recall:    {metrics['recall']:.2%}")
    print(f"   F1 Score:  {metrics['f1_score']:.2%}")
    print(f"   ROC AUC:   {metrics['roc_auc']:.2%}")
    
    print("\n[SAVED ARTIFACTS]")
    print("   [OK] model/churn_model.pkl")
    print("   [OK] model/scaler.pkl")
    print("   [OK] model/encoders.pkl")
    print("   [OK] model/metadata.json")
    
    print("\n[NEXT STEPS]")
    print("   1. Run the API: uvicorn app.main:app --reload --port 8000")
    print("   2. Run the frontend: streamlit run frontend/app.py --server.port 8501")
    print("   3. Run tests: pytest tests/test_api.py -v")
    
    print("\n" + "=" * 70)


if __name__ == "__main__":
    main()
