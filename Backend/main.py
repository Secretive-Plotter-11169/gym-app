from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from db.database import init_db
from routes.api import router
from config import get_settings

# Initialize database
init_db()

# Get settings
settings = get_settings()

# Create FastAPI app
app = FastAPI(
    title="Fit1 API",
    description="FastAPI backend for Fit1 fitness tracking app",
    version="1.0.0"
)

# ==================== CORS Configuration ====================
# This allows your Expo frontend to communicate with this backend

origins = [
    settings.frontend_url,  # Development
    settings.frontend_url_prod,  # Production
    "http://localhost:3000",  # Alternative development URL
    "http://localhost:8081",  # Expo default
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],  # Allow all HTTP methods
    allow_headers=["*"],  # Allow all headers
)

# ==================== Include Routers ====================
app.include_router(router)

# ==================== Root Endpoint ====================

@app.get("/")
async def root():
    """
    Root endpoint. Returns API information.
    """
    return {
        "message": "Welcome to Fit1 API",
        "docs": "/docs",
        "redoc": "/redoc",
        "version": "1.0.0"
    }

# ==================== Startup Event ====================

@app.on_event("startup")
async def startup():
    """
    Runs when the API starts.
    """
    print("Fit1 API is starting...")
    print(f"Database URL: {settings.database_url}")
    print(f"Debug mode: {settings.api_debug}")
    print(f"CORS origins: {origins}")


# ==================== Shutdown Event ====================

@app.on_event("shutdown")
async def shutdown():
    """
    Runs when the API shuts down.
    """
    print("Fit1 API is shutting down...")


if __name__ == "__main__":
    import uvicorn
    
    # Run the server
    uvicorn.run(
        app,
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.api_debug
    )
