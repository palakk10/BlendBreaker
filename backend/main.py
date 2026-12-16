
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine
from app import models

from app.routes.auth_routes import router as auth_router
from app.routes.prediction_routes import router as prediction_router
from app.routes.history_routes import router as history_router


# --------------------------------------------------
# 1. DATABASE INITIALIZATION
# --------------------------------------------------

# Existing tables ko preserve karega.
# Missing tables ko create karega.
Base.metadata.create_all(bind=engine)


# --------------------------------------------------
# 2. FASTAPI APPLICATION
# --------------------------------------------------

app = FastAPI(
    title="BlendBreaker API",
    description=(
        "Camouflaged Object Detection "
        "and Segmentation API"
    ),
    version="1.0.0"
)


# --------------------------------------------------
# 3. CORS CONFIGURATION
# --------------------------------------------------

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --------------------------------------------------
# 4. REGISTER API ROUTERS
# --------------------------------------------------

# Signup and login
app.include_router(auth_router)

# Object detection and segmentation
app.include_router(prediction_router)

# Save, view, and delete history
app.include_router(history_router)


# --------------------------------------------------
# 5. ROOT ENDPOINT
# --------------------------------------------------

@app.get("/")
def root():
    return {
        "message": "BlendBreaker API is running",
        "status": "success"
    }


# --------------------------------------------------
# 6. HEALTH CHECK
# --------------------------------------------------

@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


# --------------------------------------------------
# 7. RUN SERVER
# --------------------------------------------------

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host="127.0.0.1",
        port=8000,
        reload=True
    )
