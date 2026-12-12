from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.core.database import init_db
from app.api import auth, resume

# Create FastAPI app
app = FastAPI(
    title="CareerPilot AI",
    description="AI-powered career guidance and job-matching platform",
    version="0.2.0",
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize database on startup
@app.on_event("startup")
def startup_event():
    init_db()


# Health check endpoint
@app.get("/health")
def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "careerpilot-api"}


# Include routers
app.include_router(auth.router)
app.include_router(resume.router)


# Root endpoint
@app.get("/")
def root():
    return {"message": "Welcome to CareerPilot AI API", "version": "0.2.0"}