# Setup Guide - Autonomous Data Quality Engine

## Prerequisites Installation

### 1. Docker Desktop (Required for Infrastructure)
- Download from: https://www.docker.com/products/docker-desktop/
- Install and restart your computer
- Verify installation: `docker --version` and `docker-compose --version`

### 2. Java Development Kit 17+
- Download from: https://adoptium.net/
- Set JAVA_HOME environment variable
- Verify: `java -version`

### 3. Maven (for Java services)
- Download from: https://maven.apache.org/download.cgi
- Add to PATH
- Verify: `mvn -version`

### 4. Python 3.11+
- Download from: https://www.python.org/downloads/
- Ensure pip is installed
- Verify: `python --version` and `pip --version`

### 5. Node.js 18+ (for Dashboard)
- Download from: https://nodejs.org/
- Verify: `node --version` and `npm --version`

### 6. C++ Build Tools (for Scanner Service)
- Windows: Install Visual Studio 2022 with C++ Desktop Development
- Or install MinGW-w64
- CMake: https://cmake.org/download/

## Step-by-Step Setup

### Phase 1: Infrastructure Setup (Current Phase ✅)

**What we've built:**
1. ✅ Complete project structure with microservices architecture
2. ✅ Docker Compose configuration for all infrastructure services
3. ✅ Prometheus monitoring configuration
4. ✅ Service configurations (Java, Python, C++, React)

**Infrastructure Services:**
- PostgreSQL (Database)
- Apache Kafka + Zookeeper (Streaming)
- Redis (Caching)
- Elasticsearch + Kibana (Logging)
- Prometheus + Grafana (Monitoring)

### Starting Infrastructure

```bash
# Navigate to project root
cd c:\Users\vaidi\Desktop\Website\ai_white_board

# Start all infrastructure services
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### Access Points (after docker-compose up)
- PostgreSQL: `localhost:5432`
- Kafka: `localhost:29092`
- Redis: `localhost:6379`
- Elasticsearch: `http://localhost:9200`
- Kibana: `http://localhost:5601`
- Prometheus: `http://localhost:9090`
- Grafana: `http://localhost:3000` (admin/admin)

## Next Steps

### Phase 2: Core Validation Service (Java)
- Implement domain models
- Create REST API endpoints
- Build rule-based validation engine
- Integrate Kafka producers/consumers
- Add database repositories

### Phase 3: High-Performance Scanner (C++)
- Implement data parsing algorithms
- Build schema validation
- Create HTTP server for metrics
- Optimize for high throughput

### Phase 4: ML Anomaly Detection Service (Python)
- Implement Isolation Forest
- Build Autoencoder models
- Create statistical drift detection
- Develop Data Health Score calculator

### Phase 5: Integration & Testing
- Connect all microservices
- End-to-end testing
- Performance benchmarking

### Phase 6: Dashboard Development
- Build React components
- Real-time data visualization
- Alert management UI

### Phase 7: Deployment
- Kubernetes manifests
- CI/CD pipelines
- Production configurations

## Troubleshooting

### Docker Issues
- Ensure Docker Desktop is running
- Check if ports are available (5432, 9092, 6379, etc.)
- Run `docker-compose down -v` to reset volumes

### Java Service Issues
- Verify JAVA_HOME is set
- Check Maven installation
- Ensure PostgreSQL is running

### Python Service Issues
- Use virtual environment: `python -m venv venv`
- Activate: `venv\Scripts\activate` (Windows)
- Install dependencies: `pip install -r requirements.txt`

## Project Status

✅ **Completed:**
- Project architecture design
- Directory structure
- Infrastructure configuration
- Service scaffolding
- Docker configurations
- Monitoring setup

🔄 **In Progress:**
- Core service implementation

⏳ **Upcoming:**
- ML model development
- Dashboard creation
- Kubernetes deployment
