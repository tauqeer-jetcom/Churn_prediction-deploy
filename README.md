# Customer Churn Prediction

A machine-learning project for predicting whether a customer is likely to leave a service. The repository includes a Streamlit interface, prediction and model-training scripts, serialized model artifacts, and tests.

## Project overview

Customer churn prediction can help businesses identify customers who may leave and prioritize retention efforts. This project loads a trained classification model and supporting preprocessing artifacts to generate churn predictions from customer information.

## Technology

- Python
- Scikit-learn
- Streamlit
- Pandas / NumPy
- Pickle-based model and preprocessing artifacts
- Pytest

## Repository structure

```text
.
├── app.py
├── churn_prediction.py
├── train_and_save_model.py
├── requirements.txt
├── churn_model.pkl
├── scaler.pkl
├── encoders.pkl
├── metadata.json
├── tests/
├── README_START_HERE.md
├── PROJECT_SUMMARY.md
├── ARCHITECTURE_DIAGRAM.md
└── QUICK_REFERENCE.md
```

The repository also contains supporting documentation and model artifacts. Some documentation describes a larger FastAPI + Docker deployment layout; verify that those backend and deployment files are present in the current branch before following those instructions.

## Run the Streamlit application

1. Clone the repository:

   ```bash
   git clone https://github.com/tauqeer-jetcom/Churn_prediction-deploy.git
   cd Churn_prediction-deploy
   ```

2. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   # Windows
   .venv\Scripts\activate
   # macOS / Linux
   source .venv/bin/activate
   ```

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Start the app:

   ```bash
   streamlit run app.py
   ```

## Model artifacts

The project includes serialized model and preprocessing files:

- `churn_model.pkl` — trained prediction model
- `scaler.pkl` — feature scaling object
- `encoders.pkl` — categorical encoding objects
- `metadata.json` — model-related metadata

Keep the preprocessing steps and feature order consistent between training and inference.

## Training

The repository includes `train_and_save_model.py` for training and saving model artifacts. Before running it, verify that its module imports match the actual repository layout; in particular, check the `model.churn_prediction` import against the location of `churn_prediction.py`.

## API / deployment status

The Streamlit application has been documented as using a backend API at `http://localhost:8000`. The FastAPI backend source and deployment configuration described in some supporting notes were not present in the repository snapshot reviewed for this README. Add or restore those files and document the deployed API URL before presenting the API deployment as complete.

## Testing

Run the available tests with:

```bash
pytest
```

## Future improvements

- Align training-script imports with the committed project structure.
- Add and document the FastAPI backend if API-based inference is intended.
- Add reproducible setup and deployment instructions.
- Remove generated cache files and compiled Python bytecode from version control.

## Author

Tauqeer Ahmed Ansari

GitHub: https://github.com/tauqeer-jetcom
