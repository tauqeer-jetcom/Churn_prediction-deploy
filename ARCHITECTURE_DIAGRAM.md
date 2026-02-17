# System Architecture Diagram

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER INTERFACE                          │
│                                                                 │
│  ┌─────────────────────────────────────────────────────────┐  │
│  │                  Streamlit Frontend                      │  │
│  │  - Interactive Forms                                     │  │
│  │  - Data Visualization (Plotly)                          │  │
│  │  - Risk Gauges & Charts                                 │  │
│  │  - Real-time Predictions                                │  │
│  └─────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                              │
                              │ HTTPS Request
                              │ (JSON Payload)
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                          API LAYER                              │
│                                                                 │
│  ┌─────────────────────────────────────────────────────────┐  │
│  │                    FastAPI Backend                       │  │
│  │                                                          │  │
│  │  Endpoints:                                             │  │
│  │  • GET  /health        - Health check                  │  │
│  │  • POST /predict       - Single prediction             │  │
│  │  • POST /predict/batch - Batch predictions             │  │
│  │  • GET  /model/info    - Model metadata               │  │
│  │  • GET  /docs          - API documentation             │  │
│  │                                                          │  │
│  │  Features:                                              │  │
│  │  • Pydantic Validation                                  │  │
│  │  • CORS Middleware                                      │  │
│  │  • Error Handling                                       │  │
│  │  • Request Logging                                      │  │
│  └─────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                              │
                              │ Load Model
                              │ at Startup
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                      MODEL LAYER                                │
│                                                                 │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐        │
│  │ Random Forest│  │  Standard    │  │    Label     │        │
│  │   Classifier │  │   Scaler     │  │   Encoders   │        │
│  │              │  │              │  │              │        │
│  │ churn_model  │  │  scaler.pkl  │  │ encoders.pkl │        │
│  │    .pkl      │  │              │  │              │        │
│  └──────────────┘  └──────────────┘  └──────────────┘        │
│                                                                 │
│  Inference Pipeline:                                           │
│  1. Receive input data                                         │
│  2. Feature engineering                                        │
│  3. Encode categorical variables                               │
│  4. Scale numeric features                                     │
│  5. Predict with model                                         │
│  6. Calculate risk score                                       │
│  7. Generate recommendation                                    │
└─────────────────────────────────────────────────────────────────┘
```

## Deployment Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                      CLOUD PLATFORM                             │
│                    (Render / Railway / AWS)                     │
│                                                                 │
│  ┌───────────────────────────────────────────────────────────┐ │
│  │                    Docker Container                        │ │
│  │                                                            │ │
│  │  ┌─────────────────────────────────────────────────────┐ │ │
│  │  │            Python 3.10 Runtime                      │ │ │
│  │  │                                                     │ │ │
│  │  │  ┌────────────────┐    ┌────────────────┐         │ │ │
│  │  │  │   Uvicorn      │    │   FastAPI      │         │ │ │
│  │  │  │   (ASGI)       │◄───│   Application  │         │ │ │
│  │  │  └────────────────┘    └────────────────┘         │ │ │
│  │  │           │                     │                  │ │ │
│  │  │           │                     ▼                  │ │ │
│  │  │           │            ┌────────────────┐          │ │ │
│  │  │           │            │  ML Models     │          │ │ │
│  │  │           │            │  (Artifacts)   │          │ │ │
│  │  │           │            └────────────────┘          │ │ │
│  │  │           │                                        │ │ │
│  │  │           ▼                                        │ │ │
│  │  │     Port 8000                                      │ │ │
│  │  └─────────────────────────────────────────────────┘ │ │
│  │                                                        │ │
│  │  Health Checks: /health endpoint every 30s            │ │
│  │  Auto-restart on failure                              │ │
│  └───────────────────────────────────────────────────────┘ │
│                          │                                  │
│                          │ Load Balancer                    │
│                          │ HTTPS (Auto SSL)                 │
│                          ▼                                  │
│              https://your-app.onrender.com                  │
└─────────────────────────────────────────────────────────────────┘
```

## Data Flow

```
┌──────────┐
│  User    │
│ (Browser)│
└────┬─────┘
     │
     │ 1. Fill form with customer data
     │    (tenure, charges, contract, etc.)
     │
     ▼
┌─────────────────┐
│   Streamlit UI  │
│  (Frontend)     │
└────┬────────────┘
     │
     │ 2. HTTP POST request
     │    Content-Type: application/json
     │    {
     │      "tenure": 24,
     │      "monthly_charges": 70.50,
     │      "total_charges": 1692.00,
     │      "contract": "One year"
     │    }
     │
     ▼
┌─────────────────┐
│  FastAPI Server │
│  (Backend)      │
└────┬────────────┘
     │
     │ 3. Input validation (Pydantic)
     │    ✓ Check data types
     │    ✓ Validate ranges
     │    ✓ Verify required fields
     │
     ▼
┌─────────────────┐
│ Feature         │
│ Engineering     │
└────┬────────────┘
     │
     │ 4. Transform input
     │    • Calculate tenure_years = tenure / 12
     │    • Calculate avg_monthly_charges
     │    • Encode contract type
     │    • Encode internet service
     │    • Convert Yes/No to 1/0
     │
     ▼
┌─────────────────┐
│ Preprocessing   │
│ (Scaler)        │
└────┬────────────┘
     │
     │ 5. Scale features
     │    • Apply StandardScaler
     │    • Transform to normalized values
     │
     ▼
┌─────────────────┐
│ Model           │
│ Inference       │
└────┬────────────┘
     │
     │ 6. Predict
     │    • model.predict() → 0 or 1
     │    • model.predict_proba() → [0.77, 0.23]
     │
     ▼
┌─────────────────┐
│ Post-processing │
└────┬────────────┘
     │
     │ 7. Generate output
     │    • Calculate risk_score = prob * 100
     │    • Determine risk_level (High/Medium/Low)
     │    • Generate recommendation
     │    • Format response
     │
     ▼
┌─────────────────┐
│  JSON Response  │
│  {              │
│    "prediction": "Will Stay",
│    "churn_probability": 0.23,
│    "risk_score": 23,
│    "risk_level": "Low",
│    "confidence": "High",
│    "recommendation": "✅ LOW RISK..."
│  }              │
└────┬────────────┘
     │
     │ 8. Display results
     │
     ▼
┌─────────────────┐
│   Streamlit     │
│   Visualization │
│                 │
│  • Risk gauge   │
│  • Probability  │
│    charts       │
│  • Color-coded  │
│    results      │
│  • Action items │
└─────────────────┘
```

## Technology Stack

```
┌─────────────────────────────────────────────────────────────────┐
│                        TECH STACK                               │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  Frontend Layer                                                 │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │
│  │  Streamlit   │  │   Plotly     │  │   Requests   │         │
│  │   v1.31.1    │  │   v5.18.0    │  │   v2.31.0    │         │
│  └──────────────┘  └──────────────┘  └──────────────┘         │
│                                                                 │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  Backend Layer                                                  │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │
│  │   FastAPI    │  │   Uvicorn    │  │  Pydantic    │         │
│  │   v0.109.2   │  │   v0.27.1    │  │   v2.6.1     │         │
│  └──────────────┘  └──────────────┘  └──────────────┘         │
│                                                                 │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ML Layer                                                       │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │
│  │ Scikit-Learn │  │    NumPy     │  │   Pandas     │         │
│  │   v1.4.0     │  │   v1.26.4    │  │   v2.2.0     │         │
│  └──────────────┘  └──────────────┘  └──────────────┘         │
│                                                                 │
│  ┌──────────────┐                                              │
│  │   Joblib     │  (for model serialization)                  │
│  │   v1.3.2     │                                              │
│  └──────────────┘                                              │
│                                                                 │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  Infrastructure Layer                                           │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │
│  │    Docker    │  │    Docker    │  │   Python     │         │
│  │              │  │   Compose    │  │   v3.10      │         │
│  └──────────────┘  └──────────────┘  └──────────────┘         │
│                                                                 │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  Cloud Platforms (Choose One)                                  │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │
│  │   Render     │  │   Railway    │  │   AWS EC2    │         │
│  │   (Recommended)                 │  │   Google Run │         │
│  └──────────────┘  └──────────────┘  └──────────────┘         │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

## File Structure & Responsibilities

```
churn-deployment/
│
├── app/                          [API Layer]
│   ├── main.py                  → FastAPI app & endpoints
│   └── __init__.py              → Package initialization
│
├── frontend/                     [UI Layer]
│   └── app.py                   → Streamlit interface
│
├── model/                        [ML Layer]
│   ├── churn_model.pkl          → Trained classifier
│   ├── scaler.pkl               → Feature scaler
│   ├── label_encoders.pkl       → Categorical encoders
│   └── metadata.json            → Model info & metrics
│
├── tests/                        [Testing Layer]
│   ├── test_api.py              → API test suite
│   └── __init__.py
│
├── train_and_save_model.py      [Training Pipeline]
│
├── Dockerfile                    [Container Definition]
├── docker-compose.yml            [Multi-container Setup]
├── requirements.txt              [Dependencies]
│
└── Documentation
    ├── README.md                 → Project overview
    ├── DEPLOYMENT_GUIDE.md       → Step-by-step guide
    └── PROJECT_SUMMARY.md        → Quick reference
```

## Security Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                      SECURITY LAYERS                            │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  Layer 1: Input Validation                                      │
│  ┌───────────────────────────────────────────────────────────┐ │
│  │  • Pydantic models validate all inputs                    │ │
│  │  • Type checking (int, float, str)                        │ │
│  │  • Range validation (0 ≤ tenure ≤ 100)                   │ │
│  │  • Enum validation (contract types)                       │ │
│  │  • Reject malformed requests                              │ │
│  └───────────────────────────────────────────────────────────┘ │
│                                                                 │
│  Layer 2: CORS Protection                                       │
│  ┌───────────────────────────────────────────────────────────┐ │
│  │  • Configured allowed origins                             │ │
│  │  • Prevent unauthorized API access                        │ │
│  │  • Whitelist specific domains (production)                │ │
│  └───────────────────────────────────────────────────────────┘ │
│                                                                 │
│  Layer 3: Container Security                                    │
│  ┌───────────────────────────────────────────────────────────┐ │
│  │  • Non-root user (UID 1000)                               │ │
│  │  • Minimal base image (python:3.10-slim)                  │ │
│  │  • No unnecessary packages                                │ │
│  │  • Read-only file system where possible                   │ │
│  └───────────────────────────────────────────────────────────┘ │
│                                                                 │
│  Layer 4: Error Handling                                        │
│  ┌───────────────────────────────────────────────────────────┐ │
│  │  • Sanitized error messages                               │ │
│  │  • No internal stack traces to users                      │ │
│  │  • Proper HTTP status codes                               │ │
│  │  • Logging for debugging (server-side)                    │ │
│  └───────────────────────────────────────────────────────────┘ │
│                                                                 │
│  Layer 5: Environment Variables                                 │
│  ┌───────────────────────────────────────────────────────────┐ │
│  │  • No hardcoded secrets                                   │ │
│  │  • Use .env for local development                         │ │
│  │  • Cloud platform secrets for production                  │ │
│  └───────────────────────────────────────────────────────────┘ │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

## Monitoring & Logging

```
┌─────────────────────────────────────────────────────────────────┐
│                   OBSERVABILITY STACK                           │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  Health Checks                                                  │
│  ┌───────────────────────────────────────────────────────────┐ │
│  │  /health endpoint                                         │ │
│  │  • Returns: status, model_loaded, uptime                 │ │
│  │  • Called every 30s by platform                          │ │
│  │  • Auto-restart on failure                               │ │
│  └───────────────────────────────────────────────────────────┘ │
│                                                                 │
│  Application Logging                                            │
│  ┌───────────────────────────────────────────────────────────┐ │
│  │  • Request logging (input data)                          │ │
│  │  • Response logging (predictions)                        │ │
│  │  • Error logging (exceptions)                            │ │
│  │  • Performance logging (timing)                          │ │
│  │                                                           │ │
│  │  Log Levels:                                             │ │
│  │  INFO  → Normal operations                               │ │
│  │  ERROR → Exceptions & failures                           │ │
│  │  DEBUG → Detailed debugging info                         │ │
│  └───────────────────────────────────────────────────────────┘ │
│                                                                 │
│  Metrics (Future Enhancement)                                   │
│  ┌───────────────────────────────────────────────────────────┐ │
│  │  • Request count                                          │ │
│  │  • Response time distribution                            │ │
│  │  • Prediction distribution (churn/no-churn)              │ │
│  │  • Error rate                                            │ │
│  │  • Model accuracy over time                              │ │
│  └───────────────────────────────────────────────────────────┘ │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

This architecture provides:
• Scalability (stateless design)
• Reliability (health checks, auto-restart)
• Security (multiple layers)
• Maintainability (clear separation of concerns)
• Observability (logging, health checks)
