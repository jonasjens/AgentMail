"""PharmaMind API — main application entry point."""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from pharmamind.config import get_settings

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    yield
    # Shutdown


app = FastAPI(
    title="PharmaMind API",
    description="AI platform for pharmaceutical and biotech R&D",
    version="0.1.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
from pharmamind.auth.router import router as auth_router
from pharmamind.drug_discovery.router import router as drug_discovery_router
from pharmamind.clinical_trials.router import router as clinical_trials_router
from pharmamind.research.router import router as research_router
from pharmamind.ai_engine.router import router as ai_router
from pharmamind.integrations.router import router as integrations_router

app.include_router(auth_router, prefix=settings.api_prefix)
app.include_router(drug_discovery_router, prefix=settings.api_prefix)
app.include_router(clinical_trials_router, prefix=settings.api_prefix)
app.include_router(research_router, prefix=settings.api_prefix)
app.include_router(ai_router, prefix=settings.api_prefix)
app.include_router(integrations_router, prefix=settings.api_prefix)


@app.get("/")
async def root():
    return {
        "name": "PharmaMind API",
        "version": "0.1.0",
        "docs": "/docs",
    }


@app.get("/health")
async def health():
    return {"status": "healthy"}
