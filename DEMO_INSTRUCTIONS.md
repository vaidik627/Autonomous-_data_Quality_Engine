# Autonomous Data Quality Engine - Demo Instructions

## 🚀 Quick Start (Choose One)

### Option 1: Dashboard Only (Fastest - Visual Demo)
```powershell
cd services\dashboard-service
npm install
npm run dev
```
Then open: **http://localhost:3001**

### Option 2: ML Service Only (API Demo)
```powershell
cd services\ml-service
pip install fastapi uvicorn pydantic scikit-learn pandas numpy scipy
python main.py
```
Then open: **http://localhost:8081/docs**

### Option 3: Both Services (Full Demo)
**Terminal 1** (Dashboard):
```powershell
cd services\dashboard-service
npm install
npm run dev
```

**Terminal 2** (ML Service):
```powershell
cd services\ml-service
pip install fastapi uvicorn pydantic scikit-learn pandas numpy scipy
python main.py
```

---

## 📊 What You'll See

### Dashboard (http://localhost:3001)
✅ **Modern Dark Theme** with glassmorphism  
✅ **Collapsible Sidebar** with 6 navigation items  
✅ **Health Score Gauge** showing 87.5/100  
✅ **4 Stat Cards**: Datasets, Validations, Anomalies, Drift  
✅ **3 Interactive Charts**:
   - Area Chart: 24h health trend
   - Bar Chart: 6 quality dimensions
   - Donut Chart: Anomalies by dataset  
✅ **Recent Issues List** with severity badges  
✅ **Fully Responsive** design  
✅ **Smooth Animations** and hover effects  

### ML Service (http://localhost:8081/docs)
✅ **Interactive Swagger UI**  
✅ **7 REST Endpoints**:
   - `/health` - Service status
   - `/detect/anomalies` - Anomaly detection
   - `/detect/drift` - Drift detection
   - `/calculate/health-score` - ML health scoring
   - `/train/{model_name}` - Model training
   - `/metrics` - Prometheus metrics  
✅ **Try It Out** feature for testing  
✅ **Request/Response** examples  

---

## 🧪 Testing the ML Service

### 1. Health Check
```powershell
curl http://localhost:8081/health
```

### 2. Detect Anomalies (Statistical Method)
```powershell
$body = @{
    dataset_id = "test-data"
    data = @(
        @{value = 10},
        @{value = 12},
        @{value = 11},
        @{value = 100},  # Anomaly!
        @{value = 13}
    )
    detection_method = "statistical"
    sensitivity = 0.1
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:8081/detect/anomalies" `
    -Method Post `
    -Body $body `
    -ContentType "application/json"
```

**Expected Response**:
```json
{
  "dataset_id": "test-data",
  "total_records": 5,
  "anomaly_count": 1,
  "anomaly_percentage": 20.0,
  "anomaly_indices": [3],
  "method_used": "statistical"
}
```

### 3. Detect Drift
```powershell
$body = @{
    dataset_id = "sales-data"
    baseline_data = @(
        @{revenue = 100},
        @{revenue = 105},
        @{revenue = 98}
    )
    current_data = @(
        @{revenue = 150},
        @{revenue = 155},
        @{revenue = 148}
    )
    column_name = "revenue"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:8081/detect/drift" `
    -Method Post `
    -Body $body `
    -ContentType "application/json"
```

---

## 🎨 Dashboard Features to Explore

### Navigation
1. Click **Dashboard** - Main overview
2. Click **Datasets** - Dataset management (placeholder)
3. Click **Anomalies** - Anomaly viewer (placeholder)
4. Click **Rules** - Rule configuration (placeholder)
5. Click **Reports** - Report generation (placeholder)
6. Click **Settings** - Settings page (placeholder)

### Interactive Elements
- **Sidebar Toggle**: Click menu button to collapse/expand
- **Search Box**: Type to search (visual only)
- **Notification Bell**: Shows badge with count
- **User Menu**: Click to see profile
- **Charts**: Hover for tooltips
- **Issue Cards**: Hover for animation

### Responsive Design
- Resize browser window to see responsive behavior
- Mobile view: Sidebar becomes icons only
- Tablet view: 2-column grid
- Desktop view: 4-column grid

---

## 📁 Project Structure

```
ai_white_board/
├── services/
│   ├── dashboard-service/     ← React Dashboard
│   │   ├── src/
│   │   │   ├── pages/Dashboard.tsx
│   │   │   ├── components/Sidebar.tsx
│   │   │   └── components/Header.tsx
│   │   └── package.json
│   │
│   ├── ml-service/            ← Python ML API
│   │   ├── main.py
│   │   ├── ml_models/
│   │   └── services/
│   │
│   ├── validation-service/    ← Java Spring Boot
│   └── scanner-service/       ← C++ Scanner
│
├── docs/                      ← Documentation
├── docker-compose.yml         ← Full stack setup
└── README.md
```

---

## 🔧 Troubleshooting

### Dashboard Issues

**Port 3001 already in use**:
```powershell
# Find and kill process
netstat -ano | findstr :3001
taskkill /PID <PID> /F
```

**npm install fails**:
```powershell
npm cache clean --force
rm -r node_modules
npm install
```

### ML Service Issues

**Module not found**:
```powershell
# Install missing module
pip install <module-name>
```

**Port 8081 already in use**:
```powershell
# Find and kill process
netstat -ano | findstr :8081
taskkill /PID <PID> /F
```

**TensorFlow issues** (optional, for autoencoder):
```powershell
# Use CPU version if GPU fails
pip install tensorflow-cpu
```

---

## 📊 Demo Checklist

### Dashboard Demo
- [ ] Dashboard loads with dark theme
- [ ] Sidebar navigation works
- [ ] Health score shows 87.5
- [ ] All 4 stat cards display
- [ ] Area chart renders
- [ ] Bar chart renders
- [ ] Donut chart renders
- [ ] Recent issues list shows 4 items
- [ ] Hover effects work
- [ ] Responsive design works

### ML Service Demo
- [ ] Service starts without errors
- [ ] `/health` endpoint returns status
- [ ] Swagger UI loads at `/docs`
- [ ] Can test anomaly detection
- [ ] Can test drift detection
- [ ] Response format is correct
- [ ] Anomalies are detected correctly

---

## 🎯 Next Steps After Demo

1. **Install Docker** for full stack
2. **Run docker-compose up** to start all services
3. **Connect Dashboard to APIs** (currently using mock data)
4. **Add WebSocket** for real-time updates
5. **Deploy to cloud** (AWS/Azure/GCP)

---

## 📞 Support

If you encounter issues:
1. Check that ports 3001 and 8081 are available
2. Ensure Python 3.8+ and Node.js 16+ are installed
3. Review error messages in terminal
4. Check TESTING_GUIDE.md for detailed troubleshooting

---

## 🎉 Success Criteria

**Dashboard**: You should see a beautiful dark-themed dashboard with charts and data  
**ML Service**: You should be able to test API endpoints and get JSON responses  
**Both**: Dashboard can call ML service (if both running)

**Congratulations!** You've successfully run the Data Quality Engine! 🚀
