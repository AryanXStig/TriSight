# 🔍 TriSight - Complete Observability Platform

> **TriSight** stands on three pillars: **Metrics**, **Logs**, and **Traces** - providing complete visibility into your applications.

A production-ready observability stack that combines Prometheus, Grafana, Loki, Promtail, and Jaeger to give you full visibility into your microservices. TriSight makes it easy to monitor, debug, and optimize your applications.

---

## 📋 Table of Contents

- [About TriSight](#about-trisight)
- [The Three Pillars](#the-three-pillars)
- [Architecture](#architecture)
- [Tech Stack](#tech-stack)
- [Prerequisites](#prerequisites)
- [Quick Start](#quick-start)
- [Accessing the Services](#accessing-the-services)
- [How It Works](#how-it-works)
- [Example Usage](#example-usage)
- [Viewing Your Data](#viewing-your-data)
- [Troubleshooting](#troubleshooting)
- [Project Structure](#project-structure)

---

## 🎯 About TriSight

**TriSight** is a complete observability platform that helps you monitor your applications by collecting three essential types of data:

- **📊 Metrics** - Quantitative measurements like request count, latency, error rate
- **📝 Logs** - Structured text messages from your application
- **🔗 Traces** - Request flows across services (distributed tracing)

All data is unified and visualized in **Grafana**, providing a single pane of glass for your observability needs.

---

## 🏛 The Three Pillars

TriSight is built on three fundamental pillars of observability:

```
┌─────────────┐  ┌─────────────┐  ┌─────────────┐
│   METRICS   │  │    LOGS     │  │   TRACES    │
│             │  │             │  │             │
│ • Request   │  │ • Structured│  │ • Request   │
│   Count     │  │   JSON      │  │   Flow      │
│ • Latency   │  │ • Error     │  │ • Span      │
│ • Error     │  │   Messages  │  │   Timing    │
│   Rate      │  │ • Events    │  │ • Service   │
│             │  │             │  │   Dependencies│
└─────────────┘  └─────────────┘  └─────────────┘
       │                │                │
       └────────────────┼────────────────┘
                        │
                  ┌─────────────┐
                  │   GRAFANA   │
                  │  Dashboard  │
                  └─────────────┘
```

---

## 🏗 Architecture

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         TRISIGHT DEMO APPLICATION                        │
│  ┌──────────────────────────────────────────────────────────────────┐  │
│  │  FastAPI Service (Port 8000)                                     │  │
│  │  • Emits Prometheus metrics at /metrics                         │  │
│  │  • Sends traces to Jaeger via OpenTelemetry                      │  │
│  │  • Writes structured JSON logs to /var/log/app/app.log         │  │
│  └──────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────┘
                              │         │         │
                              │         │         │
        ┌─────────────────────┘         │         └─────────────────────┐
        │                               │                               │
        ▼                               ▼                               ▼
┌───────────────┐              ┌───────────────┐              ┌───────────────┐
│  PROMETHEUS   │              │    JAEGER     │              │  PROMTAIL     │
│  (Port 9090)  │              │  (Port 16686) │              │  (Log Shipper)│
│               │              │               │              │               │
│ • Scrapes     │              │ • Collects   │              │ • Reads logs  │
│   /metrics    │              │   traces      │              │   from volume  │
│ • Stores      │              │ • Stores     │              │ • Ships to     │
│   time-series │              │   spans       │              │   Loki        │
│   data        │              │ • Provides   │              │               │
│               │              │   UI          │              │               │
└───────┬───────┘              └───────────────┘              └───────┬───────┘
        │                                                              │
        │                                                              │
        └──────────────────────┐              ┌──────────────────────┘
                               │              │
                               ▼              ▼
                        ┌───────────────┐  ┌───────────────┐
                        │    LOKI       │  │   GRAFANA     │
                        │  (Port 3100)  │  │  (Port 3000)  │
                        │               │  │               │
                        │ • Stores logs │  │ • Unified     │
                        │   from        │  │   Dashboard   │
                        │   Promtail    │  │ • Metrics     │
                        │ • Log         │  │ • Logs        │
                        │   Aggregation │  │ • Traces      │
                        └───────────────┘  └───────────────┘
```

### Data Flow

1. **Metrics Flow**: `App` → Prometheus scrapes `/metrics` → Grafana queries Prometheus
2. **Logs Flow**: `App` writes logs → Promtail reads logs → Loki stores logs → Grafana queries Loki
3. **Traces Flow**: `App` sends traces → Jaeger collects traces → Grafana queries Jaeger

---

## 🛠 Tech Stack

| Component  | Purpose                                    | Port  | Technology |
| ---------- | ------------------------------------------ | ----- | ---------- |
| **Prometheus** | Collects and stores metrics (time-series database) | 9090  | Go         |
| **Grafana**    | Visualizes metrics, logs, and traces       | 3000  | Go         |
| **Loki**       | Stores logs (like Prometheus for logs)     | 3100  | Go         |
| **Promtail**   | Ships logs from files to Loki              | -     | Go         |
| **Jaeger**     | Collects and visualizes distributed traces | 16686 | Go         |
| **Demo App**   | FastAPI service with full instrumentation  | 8000  | Python     |

---

## ✅ Prerequisites

- **Docker** (version 20.10 or higher)
- **Docker Compose** (version 2.0 or higher)

To check if you have them installed:

```bash
docker --version
docker-compose --version
```

---

## 🚀 Quick Start

### 1. Clone the Repository

```bash
git clone https://github.com/AryanXStig/TriSight.git
cd TriSight
```

### 2. Start All Services

```bash
docker-compose up -d
```

This will:
- Build the TriSight demo application
- Start all observability services
- Configure Grafana with datasources automatically

### 3. Wait for Services to Start

Give it about 30-60 seconds for all services to be ready. Check status:

```bash
docker-compose ps
```

All services should show `Up` status.

### 4. Generate Some Traffic

Make some requests to the demo app to generate metrics, logs, and traces:

```bash
# Windows PowerShell
curl http://localhost:8000/
curl http://localhost:8000/health
curl http://localhost:8000/users
curl -Method POST http://localhost:8000/payments

# Linux/Mac
curl http://localhost:8000/
curl http://localhost:8000/health
curl http://localhost:8000/users
curl -X POST http://localhost:8000/payments
```

Or use your browser to visit: `http://localhost:8000`

---

## 🌐 Accessing the Services

Once everything is running, access the services at:

| Service    | URL                          | Credentials        | Purpose                    |
| ---------- | ---------------------------- | ------------------ | -------------------------- |
| **Grafana**    | http://localhost:3000       | admin / admin      | Unified dashboard          |
| **Prometheus** | http://localhost:9090       | No login required  | Metrics query interface    |
| **Jaeger UI**  | http://localhost:16686      | No login required  | Trace visualization        |
| **Demo App**   | http://localhost:8000       | No login required  | TriSight demo application  |
| **Loki**       | http://localhost:3100/ready | No login required  | Log storage API            |

> **⚠️ Security Note**: Default Grafana credentials are `admin/admin` - **change this in production!**

---

## 🔧 How It Works

### TriSight Demo Application

The demo app (`app/main.py`) is a FastAPI service that demonstrates all three pillars:

- **📊 Metrics**: Exposes Prometheus metrics at `/metrics` endpoint
- **📝 Logs**: Writes structured JSON logs to `/var/log/app/app.log`
- **🔗 Traces**: Sends traces to Jaeger using OpenTelemetry

Available endpoints:
- `GET /` - Home page (returns TriSight welcome message)
- `GET /health` - Health check endpoint
- `GET /users` - List users (generates traces and logs)
- `POST /payments` - Create a payment (simulates external API call with tracing)
- `GET /metrics` - Prometheus metrics endpoint

### Prometheus (Metrics Pillar)

- Scrapes metrics from the app every 15 seconds
- Configuration: `prometheus/prometheus.yml`
- Stores metrics in a time-series database
- Query interface available at http://localhost:9090

### Loki & Promtail (Logs Pillar)

- **Promtail** watches `/var/log/app/app.log` (shared Docker volume)
- **Loki** stores the logs (similar to Prometheus but for logs)
- Configuration files:
  - `loki/loki-config.yml`
  - `promtail/promtail-config.yml`

### Jaeger (Traces Pillar)

- Receives traces from the app via OpenTelemetry
- Stores trace data and provides a UI for visualization
- Automatically configured in Grafana
- Supports OTLP (OpenTelemetry Protocol)

### Grafana (Unified Dashboard)

- Pre-configured with three datasources:
  1. **Prometheus** (for metrics) - Default datasource
  2. **Loki** (for logs)
  3. **Jaeger** (for traces)
- Configuration: `grafana/provisioning/datasources/datasources.yml`
- Single pane of glass for all observability data

---

## 📊 Example Usage

### View Metrics in Grafana

1. Open http://localhost:3000
2. Login with `admin` / `admin`
3. Go to **Explore** (compass icon on the left)
4. Select **Prometheus** datasource
5. Try these queries:

```promql
# Request count
request_count

# Request rate per second
rate(request_count[5m])

# Average latency
rate(request_latency_seconds_sum[5m]) / rate(request_latency_seconds_count[5m])

# Error rate
rate(error_count[5m])

# 95th percentile latency
histogram_quantile(0.95, rate(request_latency_seconds_bucket[5m]))
```

### View Logs in Grafana

1. Go to **Explore** in Grafana
2. Select **Loki** datasource
3. Try these queries:

```logql
# All logs
{job="demo-app"}

# Error logs only
{job="demo-app"} |= "error"

# Logs from last 5 minutes
{job="demo-app"} [5m]

# Logs containing specific text
{job="demo-app"} |= "payment"
```

### View Traces in Grafana

1. Go to **Explore** in Grafana
2. Select **Jaeger** datasource
3. Select a service: `demo-app`
4. Click **Run Query** to see traces

Or use Jaeger UI directly:
1. Open http://localhost:16686
2. Select `demo-app` from the service dropdown
3. Click **Find Traces**
4. Click on a trace to see the detailed span timeline

### View Metrics in Prometheus

1. Open http://localhost:9090
2. Go to **Graph** tab
3. Type a metric name (e.g., `request_count`)
4. Click **Execute**
5. View the graph or table view

---

## 🎨 Creating Dashboards

### Quick Dashboard Creation

1. In Grafana, go to **Dashboards** → **New Dashboard**
2. Add panels:
   - **Metrics Panel**: Query Prometheus (e.g., `request_count`)
   - **Logs Panel**: Query Loki (e.g., `{job="demo-app"}`)
   - **Traces Panel**: Query Jaeger (select service `demo-app`)

### Recommended Panels for TriSight

- **Request Rate**: `rate(request_count[5m])`
- **Error Rate**: `rate(error_count[5m])`
- **Latency (p50, p95, p99)**: `histogram_quantile(0.95, rate(request_latency_seconds_bucket[5m]))`
- **Logs Panel**: `{job="demo-app"}`
- **Traces Panel**: Jaeger datasource with service `demo-app`

### Importing Pre-built Dashboards

You can import popular dashboards from [Grafana Dashboards](https://grafana.com/grafana/dashboards/):
- Prometheus Node Exporter
- Loki Logs
- Jaeger Traces

---

## 🛑 Stopping the Services

```bash
docker-compose down
```

To also remove volumes (clears all data):

```bash
docker-compose down -v
```

---

## 🔍 Troubleshooting

### Services Won't Start

1. **Check if ports are in use:**
   ```bash
   # Windows PowerShell
   netstat -ano | findstr "3000 8000 9090 16686 3100"
   
   # Linux/Mac
   lsof -i :3000 -i :8000 -i :9090 -i :16686 -i :3100
   ```

2. **Check Docker logs:**
   ```bash
   docker-compose logs
   docker-compose logs app
   docker-compose logs prometheus
   docker-compose logs grafana
   ```

3. **Restart services:**
   ```bash
   docker-compose restart
   ```

### No Data in Grafana

1. **Make sure the app is generating traffic:**
   ```bash
   curl http://localhost:8000/users
   ```

2. **Check if Prometheus is scraping:**
   - Go to http://localhost:9090/targets
   - Should show `app` target as "UP"

3. **Check if logs are being written:**
   ```bash
   docker exec demo-app cat /var/log/app/app.log
   ```

4. **Verify datasources in Grafana:**
   - Go to Configuration → Data Sources
   - All three (Prometheus, Loki, Jaeger) should be green

5. **Check if traces are being sent:**
   - Go to http://localhost:16686
   - Select `demo-app` service
   - You should see traces after making requests

### Can't Access Services

1. **Check if containers are running:**
   ```bash
   docker-compose ps
   ```

2. **Check container logs:**
   ```bash
   docker logs demo-app
   docker logs prometheus
   docker logs grafana
   docker logs jaeger
   ```

3. **Verify network connectivity:**
   ```bash
   docker network ls
   docker network inspect trisight_default
   ```

### Reset Everything

```bash
# Stop and remove everything
docker-compose down -v

# Remove all images (optional)
docker-compose down --rmi all

# Start fresh
docker-compose up -d --build
```

---

## 📁 Project Structure

```
TriSight/
├── docker-compose.yml              # Main orchestration file
├── README.md                        # This file
├── LICENSE                          # MIT License
├── .gitignore                      # Git ignore rules
│
├── prometheus/
│   └── prometheus.yml              # Prometheus scrape configuration
│
├── loki/
│   └── loki-config.yml             # Loki storage configuration
│
├── promtail/
│   └── promtail-config.yml        # Promtail log shipping configuration
│
├── grafana/
│   └── provisioning/
│       └── datasources/
│           └── datasources.yml    # Auto-configure Grafana datasources
│
└── app/
    ├── Dockerfile                  # Demo app container definition
    ├── requirements.txt            # Python dependencies
    └── main.py                     # FastAPI app with full instrumentation
```

---

## 🎓 Learning Resources

- **Prometheus**: https://prometheus.io/docs/
- **Grafana**: https://grafana.com/docs/
- **Loki**: https://grafana.com/docs/loki/latest/
- **Jaeger**: https://www.jaegertracing.io/docs/
- **OpenTelemetry**: https://opentelemetry.io/docs/
- **FastAPI**: https://fastapi.tiangolo.com/

---

## 📝 Notes

- Default Grafana credentials are `admin/admin` - **change this in production!**
- All data is stored in Docker volumes and will persist between restarts
- The demo app uses OpenTelemetry for tracing (industry standard)
- Logs are written in JSON format for easy parsing by Loki
- All services are configured for development - adjust for production use

---

## 🤝 Contributing

Contributions are welcome! Feel free to:
- Add more demo services
- Create pre-built Grafana dashboards
- Add alerting rules
- Implement log retention policies
- Improve documentation

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 👤 Author

**AryanXStig**

- GitHub: [@AryanXStig](https://github.com/AryanXStig)

---

**Built with ❤️ using the three pillars of observability: Metrics, Logs, and Traces**

**Happy Observing with TriSight! 🎉**
