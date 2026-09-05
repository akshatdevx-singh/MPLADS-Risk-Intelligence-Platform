"""FastAPI Application Entrypoint for the MPLADS Risk Intelligence Platform.

Positioning:
"We are not replacing eSAKSHI. We are making eSAKSHI intelligent."

The platform identifies anomalies, compliance observations, potential risk indicators,
and verification priorities for human review.
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.api.routes import router
from backend.services.risk_repository import repository


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager to load and index immutable artifacts once at startup."""
    print("[Main] Initializing RiskIntelligenceRepository...")
    repository.initialize()
    if repository.is_ready:
        print("[Main] RiskIntelligenceRepository ready with all Stage 1-5B artifacts.")
    else:
        print(f"[Main] RiskIntelligenceRepository failed to initialize: {repository.load_error}")
    yield
    print("[Main] Shutting down Risk Intelligence API.")


app = FastAPI(
    title="MPLADS Risk Intelligence & Early Warning Platform API",
    description=(
        "AI-powered intelligence and early warning layer over authorized MPLADS data. "
        "Provides decision-support risk prioritization, multi-dimensional compliance "
        "monitoring, and statistical anomaly indicators for administrative and audit review."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

# Enable CORS for frontend dashboard integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount API routers
app.include_router(router)


@app.get("/", tags=["Root"])
def root():
    """Root platform status and documentation pointer."""
    return {
        "platform": "MPLADS Risk Intelligence & Early Warning Platform",
        "tagline": "We are not replacing eSAKSHI. We are making eSAKSHI intelligent.",
        "version": "1.0.0",
        "health_endpoint": "/api/health",
        "documentation": "/docs",
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.main:app", host="0.0.0.0", port=8000, reload=False)
