# 🚀 Quick Reference Card - Churn Prediction Deployment

## 📥 Download & Setup (5 minutes)

```bash
# 1. Download the churn-deployment folder
# 2. Navigate to it
cd churn-deployment

# 3. Place your model files from Colab:
#    - churn_model.pkl → model/
#    - scaler.pkl → model/
```

## ⚡ Run Locally

### Option A: Docker (Recommended)
```bash
docker-compose up --build
# API: http://localhost:8000
# Frontend: http://localhost:8501
```

### Option B: Python Virtual Environment
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app/main.py  # Terminal 1
streamlit run frontend/app.py  # Terminal 2
```

## 🧪 Test Your API

```bash
# Health check
curl http://localhost:8000/health

# Make prediction
curl -X POST "http://localhost:8000/predict" \
  -H "Content-Type: application/json" \
  -d '{
    "tenure": 24,
    "monthly_charges": 70.50,
    "total_charges": 1692.00,
    "contract": "One year"
  }'

# Run test suite
python tests/test_api.py
```

## 🌐 Deploy to Render (10 minutes)

1. **Push to GitHub:**
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git remote add origin https://github.com/YOUR_USERNAME/churn-api.git
   git push -u origin main
   ```

2. **Deploy on Render:**
   - Go to render.com → New Web Service
   - Connect your GitHub repo
   - Build: `pip install -r requirements.txt`
   - Start: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
   - Deploy!

3. **Your API will be live at:**
   `https://your-app-name.onrender.com`

## 📊 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | API info |
| `/health` | GET | Health check |
| `/predict` | POST | Single prediction |
| `/predict/batch` | POST | Batch predictions |
| `/model/info` | GET | Model metadata |
| `/docs` | GET | Interactive docs |

## 💻 Sample Requests

### Python
```python
import requests

response = requests.post(
    "http://localhost:8000/predict",
    json={
        "tenure": 24,
        "monthly_charges": 70.50,
        "total_charges": 1692.00,
        "contract": "One year",
        "internet_service": "Fiber optic",
        "payment_method": "Electronic check",
        "paperless_billing": "Yes",
        "partner": "Yes",
        "dependents": "No"
    }
)

result = response.json()
print(f"Risk Score: {result['risk_score']}/100")
```

### JavaScript
```javascript
fetch('http://localhost:8000/predict', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    tenure: 24,
    monthly_charges: 70.50,
    total_charges: 1692.00,
    contract: "One year"
  })
})
.then(res => res.json())
.then(data => console.log(data));
```

## 🔧 Common Commands

### Docker
```bash
# Build and run
docker-compose up --build

# Run in background
docker-compose up -d

# View logs
docker-compose logs -f

# Stop containers
docker-compose down

# Rebuild after changes
docker-compose up --build --force-recreate
```

### Local Development
```bash
# Activate virtual environment
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# Install new package
pip install package-name
pip freeze > requirements.txt

# Run API with auto-reload
uvicorn app.main:app --reload

# Run tests
python tests/test_api.py
pytest tests/ -v
```

## 🐛 Troubleshooting

| Problem | Solution |
|---------|----------|
| Model not loading | Check file paths, ensure .pkl files in model/ |
| Port 8000 busy | `lsof -i :8000` then `kill -9 PID` |
| CORS error | Update `allow_origins` in app/main.py |
| Import errors | Reinstall: `pip install -r requirements.txt` |
| Docker build fails | `docker system prune -a` then rebuild |

## 📁 File Structure

```
churn-deployment/
├── app/main.py              # FastAPI backend ⭐
├── frontend/app.py          # Streamlit UI ⭐
├── model/                   # Place .pkl files here ⭐
├── tests/test_api.py        # Test suite
├── requirements.txt         # Dependencies ⭐
├── Dockerfile              # Container config ⭐
├── docker-compose.yml      # Multi-container setup
└── README.md               # Documentation
```

## 🎯 Required Files for Deployment

- ✅ `churn_model.pkl` (your trained model)
- ✅ `scaler.pkl` (your feature scaler)
- ✅ `requirements.txt` (dependencies)
- ✅ `Dockerfile` (container definition)
- ✅ `app/main.py` (API code)
- ✅ `README.md` (documentation)

## 🎥 Demo Video Checklist

Show in this order:
1. ✅ GitHub repository (30 sec)
2. ✅ Local testing with Postman/curl (1 min)
3. ✅ Streamlit frontend demo (1 min)
4. ✅ Different risk scenarios (1 min)
5. ✅ Deployed URL working (30 sec)
6. ✅ API docs at /docs (30 sec)

**Total: 4-5 minutes**

## 📱 URLs to Share

After deployment, share these:
- **API:** https://your-app.onrender.com
- **Frontend:** https://your-app.streamlit.app
- **Docs:** https://your-app.onrender.com/docs
- **GitHub:** https://github.com/yourusername/churn-api
- **Video:** [Your demo video link]

## 🎓 What This Demonstrates

✅ ML model deployment  
✅ API development (FastAPI)  
✅ UI development (Streamlit)  
✅ Containerization (Docker)  
✅ Cloud deployment  
✅ Testing & documentation  
✅ Production best practices  

## 💡 Pro Tips

1. **Test locally first** before deploying
2. **Use Docker** to avoid environment issues
3. **Check logs** when debugging: `docker-compose logs`
4. **Start simple** - get basic version working, then enhance
5. **Document everything** - write clear README

## 🔗 Important Links

- **Render Dashboard:** https://dashboard.render.com
- **FastAPI Docs:** https://fastapi.tiangolo.com
- **Streamlit Docs:** https://docs.streamlit.io
- **Docker Docs:** https://docs.docker.com

## 📞 Support

If stuck:
1. Check DEPLOYMENT_GUIDE.md
2. Review error logs
3. Test health endpoint first
4. Verify model files are present
5. Check Docker/API logs

## ✨ Next Steps After Deployment

1. Add to portfolio
2. Share on LinkedIn
3. Add authentication
4. Implement monitoring
5. Add batch predictions
6. Write blog post about it

---

## 🎯 5-Minute Deployment

**Fastest path from zero to deployed:**

```bash
# 1. Get code (1 min)
cd churn-deployment

# 2. Add your models (30 sec)
cp ~/Downloads/*.pkl model/

# 3. Test locally (1 min)
docker-compose up

# 4. Push to GitHub (1 min)
git init && git add . && git commit -m "Deploy"
git remote add origin YOUR_REPO_URL
git push -u origin main

# 5. Deploy on Render (1.5 min)
# - Connect repo
# - Click deploy
# - Wait for build

# Done! 🎉
```

---

**Quick Start:** `./start.sh`  
**Full Guide:** Read `DEPLOYMENT_GUIDE.md`  
**Architecture:** See `ARCHITECTURE_DIAGRAM.md`

**Ready to deploy?** Start with Step 1! 🚀
