"""
Churn Prediction Frontend
--------------------------
Beautiful Streamlit interface for the Churn Prediction API.

Features:
- Interactive input forms
- Real-time predictions
- Risk gauges and visualizations
- API health monitoring
"""

import streamlit as st
import requests
import plotly.graph_objects as go
import plotly.express as px
from typing import Dict, Any
import time

# Page configuration
st.set_page_config(
    page_title="Churn Prediction App",
    page_icon="graph",
    layout="wide",
    initial_sidebar_state="expanded"
)

# API Configuration
API_URL = "http://localhost:8000"

# Custom CSS for beautiful UI
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        padding: 1rem 0;
    }
    .subheader {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin: 1rem 0;
    }
    .risk-high {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
    }
    .risk-medium {
        background: linear-gradient(135deg, #ffecd2 0%, #fcb69f 100%);
    }
    .risk-low {
        background: linear-gradient(135deg, #a8edea 0%, #fed6e3 100%);
    }
</style>
""", unsafe_allow_html=True)

def check_api_health() -> bool:
    """Check if API is running and healthy."""
    try:
        response = requests.get(f"{API_URL}/health", timeout=2)
        return response.status_code == 200
    except:
        return False

def get_model_info() -> Dict[str, Any]:
    """Get model metadata from API."""
    try:
        response = requests.get(f"{API_URL}/model/info", timeout=2)
        if response.status_code == 200:
            return response.json()
        return {}
    except:
        return {}

def make_prediction(customer_data: Dict[str, Any]) -> Dict[str, Any]:
    """Send prediction request to API."""
    try:
        response = requests.post(
            f"{API_URL}/predict",
            json=customer_data,
            timeout=5
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            st.error(f"API Error: {response.status_code} - {response.text}")
            return None
    except requests.exceptions.ConnectionError:
        st.error("❌ Cannot connect to API. Make sure the backend is running at http://localhost:8000")
        return None
    except Exception as e:
        st.error(f"Error: {str(e)}")
        return None

def create_risk_gauge(risk_score: int) -> go.Figure:
    """Create a beautiful risk gauge chart."""
    # Determine color based on risk
    if risk_score >= 70:
        color = "#f5576c"
    elif risk_score >= 40:
        color = "#fcb69f"
    else:
        color = "#4ade80"
    
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=risk_score,
        domain={'x': [0, 1], 'y': [0, 1]},
        title={'text': "Churn Risk Score", 'font': {'size': 24}},
        gauge={
            'axis': {'range': [0, 100], 'tickwidth': 1, 'tickcolor': "darkblue"},
            'bar': {'color': color},
            'bgcolor': "white",
            'borderwidth': 2,
            'bordercolor': "gray",
            'steps': [
                {'range': [0, 40], 'color': '#e0f7e9'},
                {'range': [40, 70], 'color': '#fff4e6'},
                {'range': [70, 100], 'color': '#ffe0e0'}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': 70
            }
        }
    ))
    
    fig.update_layout(
        height=300,
        margin=dict(l=20, r=20, t=50, b=20),
        paper_bgcolor="rgba(0,0,0,0)",
        font={'size': 16}
    )
    
    return fig

def create_probability_chart(churn_prob: float, retention_prob: float) -> go.Figure:
    """Create probability comparison bar chart."""
    fig = go.Figure(data=[
        go.Bar(
            name='Probability',
            x=['Will Stay', 'Will Churn'],
            y=[retention_prob * 100, churn_prob * 100],
            marker_color=['#4ade80', '#f5576c'],
            text=[f'{retention_prob*100:.1f}%', f'{churn_prob*100:.1f}%'],
            textposition='auto',
        )
    ])
    
    fig.update_layout(
        title="Prediction Probabilities",
        yaxis_title="Probability (%)",
        height=300,
        showlegend=False,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font={'size': 14}
    )
    
    return fig

def main():
    """Main application."""
    
    # Header
    st.markdown('<div class="main-header">Customer Churn Predictor</div>', unsafe_allow_html=True)
    st.markdown('<div class="subheader">AI-Powered Customer Retention Intelligence</div>', unsafe_allow_html=True)
    
    # Check API health
    api_healthy = check_api_health()
    
    # Sidebar
    with st.sidebar:
        st.header("Configuration")
        
        # API Status
        if api_healthy:
            st.success("[OK] API Connected")
        else:
            st.error("[ERROR] API Offline")
            st.info("Start the API with:\n```\nuvicorn app.main:app --reload\n```")
        
        st.markdown("---")
        
        # Model Info
        if api_healthy:
            st.subheader("Model Information")
            model_info = get_model_info()
            
            if model_info:
                st.write(f"**Type:** {model_info.get('model_type', 'N/A')}")
                
                metrics = model_info.get('metrics', {})
                if metrics:
                    st.write(f"**Accuracy:** {metrics.get('accuracy', 0):.2%}")
                    st.write(f"**F1 Score:** {metrics.get('f1_score', 0):.3f}")
                    st.write(f"**ROC AUC:** {metrics.get('roc_auc', 0):.3f}")
        
        st.markdown("---")
        st.markdown("### About")
        st.markdown("""
        This app uses machine learning to predict customer churn risk.
        
        **Risk Levels:**
        - Low (0-39%)
        - Medium (40-69%)
        - High (70-100%)
        """)
    
    # Main content
    if not api_healthy:
        st.warning("Please start the API backend to use the prediction service.")
        st.code("uvicorn app.main:app --reload", language="bash")
        return
    
    # Create tabs
    tab1, tab2, tab3 = st.tabs(["Predict", "Analytics", "Documentation"])
    
    with tab1:
        st.header("Customer Information")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Account Details")
            
            tenure = st.slider(
                "Tenure (months)",
                min_value=0,
                max_value=100,
                value=24,
                help="Number of months the customer has been with the company"
            )
            
            monthly_charges = st.number_input(
                "Monthly Charges ($)",
                min_value=0.0,
                max_value=200.0,
                value=70.50,
                step=0.50,
                help="Current monthly charges"
            )
            
            total_charges = st.number_input(
                "Total Charges ($)",
                min_value=0.0,
                value=float(tenure * monthly_charges),
                step=10.0,
                help="Total amount charged over the relationship"
            )
            
            contract = st.selectbox(
                "Contract Type",
                options=["Month-to-month", "One year", "Two year"],
                help="Type of contract agreement"
            )
        
        with col2:
            st.subheader("Services & Demographics")
            
            internet_service = st.selectbox(
                "Internet Service",
                options=["Fiber optic", "DSL", "No"],
                help="Type of internet service"
            )
            
            payment_method = st.selectbox(
                "Payment Method",
                options=["Electronic check", "Mailed check", "Bank transfer (automatic)", "Credit card (automatic)"],
                help="How the customer pays"
            )
            
            paperless_billing = st.radio(
                "Paperless Billing",
                options=["Yes", "No"],
                horizontal=True
            )
            
            partner = st.radio(
                "Has Partner",
                options=["Yes", "No"],
                horizontal=True
            )
            
            dependents = st.radio(
                "Has Dependents",
                options=["Yes", "No"],
                horizontal=True
            )
        
        # Predict button
        st.markdown("---")
        
        if st.button("Predict Churn Risk", type="primary", use_container_width=True):
            # Prepare data
            customer_data = {
                "tenure": tenure,
                "monthly_charges": monthly_charges,
                "total_charges": total_charges,
                "contract": contract,
                "internet_service": internet_service,
                "payment_method": payment_method,
                "paperless_billing": paperless_billing,
                "partner": partner,
                "dependents": dependents
            }
            
            # Make prediction
            with st.spinner("Analyzing customer data..."):
                result = make_prediction(customer_data)
            
            if result:
                st.success("[OK] Prediction Complete!")
                
                # Display results
                st.markdown("---")
                st.header("Prediction Results")
                
                # Main metrics
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    pred_emoji = "[!]" if result['prediction'] == "Will Churn" else "[OK]"
                    st.metric(
                        "Prediction",
                        f"{pred_emoji} {result['prediction']}"
                    )
                
                with col2:
                    st.metric(
                        "Risk Level",
                        result['risk_level'],
                        delta=f"{result['risk_score']}% risk"
                    )
                
                with col3:
                    st.metric(
                        "Confidence",
                        result['confidence']
                    )
                
                # Visualizations
                st.markdown("---")
                
                viz_col1, viz_col2 = st.columns(2)
                
                with viz_col1:
                    # Risk gauge
                    gauge_fig = create_risk_gauge(result['risk_score'])
                    st.plotly_chart(gauge_fig, use_container_width=True)
                
                with viz_col2:
                    # Probability chart
                    prob_fig = create_probability_chart(
                        result['churn_probability'],
                        result['retention_probability']
                    )
                    st.plotly_chart(prob_fig, use_container_width=True)
                
                # Recommendation
                st.markdown("---")
                st.subheader("Recommendation")
                
                if result['risk_level'] == "High":
                    st.error(result['recommendation'])
                elif result['risk_level'] == "Medium":
                    st.warning(result['recommendation'])
                else:
                    st.success(result['recommendation'])
    
    with tab2:
        st.header("Model Analytics")
        
        model_info = get_model_info()
        
        if model_info and 'metrics' in model_info:
            metrics = model_info['metrics']
            
            st.subheader("Model Performance Metrics")
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Accuracy", f"{metrics.get('accuracy', 0):.2%}")
            with col2:
                st.metric("Precision", f"{metrics.get('precision', 0):.2%}")
            with col3:
                st.metric("Recall", f"{metrics.get('recall', 0):.2%}")
            with col4:
                st.metric("F1 Score", f"{metrics.get('f1_score', 0):.3f}")
            
            st.markdown("---")
            
            # Create metrics visualization
            metrics_df = {
                'Metric': ['Accuracy', 'Precision', 'Recall', 'F1 Score'],
                'Score': [
                    metrics.get('accuracy', 0),
                    metrics.get('precision', 0),
                    metrics.get('recall', 0),
                    metrics.get('f1_score', 0)
                ]
            }
            
            fig = px.bar(
                metrics_df,
                x='Metric',
                y='Score',
                title='Model Performance Overview',
                color='Score',
                color_continuous_scale='viridis'
            )
            fig.update_layout(showlegend=False, height=400)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Model metrics not available.")
    
    with tab3:
        st.header("API Documentation")
        
        st.markdown("""
        ### Available Endpoints
        
        #### `GET /health`
        Check API health status
        
        #### `POST /predict`
        Make a single customer churn prediction
        
        **Request Body:**
        ```json
        {
          "tenure": 24,
          "monthly_charges": 70.50,
          "total_charges": 1692.00,
          "contract": "One year",
          "internet_service": "Fiber optic",
          "payment_method": "Electronic check",
          "paperless_billing": "Yes",
          "partner": "No",
          "dependents": "No"
        }
        ```
        
        **Response:**
        ```json
        {
          "prediction": "Will Stay",
          "churn_probability": 0.23,
          "retention_probability": 0.77,
          "risk_score": 23,
          "risk_level": "Low",
          "confidence": "High",
          "recommendation": "[OK] LOW RISK: Customer appears satisfied..."
        }
        ```
        
        #### `POST /predict/batch`
        Make predictions for multiple customers
        
        #### `GET /model/info`
        Get model metadata and performance metrics
        
        ### Testing with cURL
        
        ```bash
        curl -X POST "http://localhost:8000/predict" \\
          -H "Content-Type: application/json" \\
          -d '{
            "tenure": 24,
            "monthly_charges": 70.50,
            "total_charges": 1692.00,
            "contract": "One year"
          }'
        ```
        
        ### Interactive API Documentation
        
        Visit [http://localhost:8000/docs](http://localhost:8000/docs) for interactive Swagger UI documentation.
        """)
        
        st.info("Tip: You can also access the API directly using any HTTP client like Postman, Insomnia, or your own applications.")

if __name__ == "__main__":
    main()
