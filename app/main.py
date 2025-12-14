import logging
import os
import time
from typing import Dict, List

import requests
from fastapi import FastAPI, Request, Response
from opentelemetry import trace
from opentelemetry.exporter.jaeger.thrift import JaegerExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.instrumentation.requests import RequestsInstrumentor
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from prometheus_client import Counter, Histogram, generate_latest
from prometheus_client import multiprocess  # type: ignore
from prometheus_client import CollectorRegistry
from prometheus_client import CONTENT_TYPE_LATEST
from pythonjsonlogger import jsonlogger


SERVICE_NAME = os.getenv("SERVICE_NAME", "demo-app")
LOG_PATH = os.getenv("LOG_PATH", "/var/log/app/app.log")


def setup_logging() -> None:
    """Configure JSON logging to a shared file for Promtail."""
    os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)
    logger = logging.getLogger()
    logger.setLevel(logging.INFO)

    log_handler = logging.FileHandler(LOG_PATH)
    formatter = jsonlogger.JsonFormatter("%(asctime)s %(levelname)s %(name)s %(message)s")
    log_handler.setFormatter(formatter)

    # Clean up any default handlers to avoid duplicate logs.
    logger.handlers.clear()
    logger.addHandler(log_handler)


def setup_tracing() -> None:
    """Initialize Jaeger exporter and instrument FastAPI + requests."""
    tracer_provider = TracerProvider(resource=Resource.create({"service.name": SERVICE_NAME}))
    jaeger_exporter = JaegerExporter(
        agent_host_name=os.getenv("JAEGER_AGENT_HOST", "localhost"),
        agent_port=int(os.getenv("JAEGER_AGENT_PORT", "6831")),
    )
    span_processor = BatchSpanProcessor(jaeger_exporter)
    tracer_provider.add_span_processor(span_processor)
    trace.set_tracer_provider(tracer_provider)
    RequestsInstrumentor().instrument()


setup_logging()
setup_tracing()

app = FastAPI(title="TriSight Demo App", version="1.0.0", description="TriSight - Metrics, Logs, and Traces Observability Platform")
FastAPIInstrumentor.instrument_app(app)
tracer = trace.get_tracer(__name__)

registry = CollectorRegistry()
if "prometheus_multiproc_dir" in os.environ:
    multiprocess.MultiProcessCollector(registry)

REQUEST_COUNT = Counter(
    "request_count",
    "Total HTTP requests",
    ["method", "endpoint", "status_code"],
    registry=registry,
)
REQUEST_LATENCY = Histogram(
    "request_latency_seconds",
    "Request latency",
    ["method", "endpoint"],
    buckets=(0.01, 0.05, 0.1, 0.3, 0.5, 1, 2, 5),
    registry=registry,
)
ERROR_COUNT = Counter(
    "error_count",
    "Total failed requests",
    ["method", "endpoint"],
    registry=registry,
)


@app.middleware("http")
async def metrics_middleware(request: Request, call_next):
    start_time = time.perf_counter()
    response = await call_next(request)
    latency = time.perf_counter() - start_time

    endpoint = request.url.path
    REQUEST_COUNT.labels(request.method, endpoint, response.status_code).inc()
    REQUEST_LATENCY.labels(request.method, endpoint).observe(latency)
    if response.status_code >= 500:
        ERROR_COUNT.labels(request.method, endpoint).inc()
    return response


@app.get("/health")
async def health() -> Dict[str, str]:
    with tracer.start_as_current_span("health_check"):
        logging.info("health check ok")
        return {"status": "ok"}


@app.get("/users")
async def list_users() -> List[Dict[str, str]]:
    with tracer.start_as_current_span("list_users") as span:
        users = [{"id": "1", "name": "Alice"}, {"id": "2", "name": "Bob"}]
        logging.info("users listed", extra={"count": len(users)})
        span.set_attribute("demo.users.count", len(users))
        return users


@app.post("/payments")
async def create_payment() -> Dict[str, str]:
    with tracer.start_as_current_span("create_payment") as span:
        # Simulate calling an external dependency so traces include it.
        try:
            requests.get("https://httpbin.org/status/200", timeout=2)
            logging.info("payment processed")
            span.set_attribute("demo.payment.status", "success")
            return {"status": "processed"}
        except requests.RequestException as exc:
            logging.error("payment failed", extra={"error": str(exc)})
            span.record_exception(exc)
            span.set_attribute("demo.payment.status", "failed")
            raise


@app.get("/metrics")
async def metrics():
    data = generate_latest(registry)
    return Response(content=data, media_type=CONTENT_TYPE_LATEST)


@app.get("/")
async def root():
    with tracer.start_as_current_span("home"):
        logging.info("home page visited")
        return {"message": "Welcome to TriSight - Your Complete Observability Platform!", "pillars": ["Metrics", "Logs", "Traces"]}

