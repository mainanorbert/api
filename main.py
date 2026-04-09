"""API entrypoint for Vercel deployment."""

import os
from dotenv import load_dotenv

# Load .env only for local development (Vercel uses dashboard environment variables)
_api_dir = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(_api_dir, "..", ".env"), override=True)
load_dotenv(os.path.join(_api_dir, ".env"), override=True)

from app.main import create_app

# Create the FastAPI app (this includes all your routers: health, stream, subscription)
app = create_app()

# Make it explicit for Vercel
__all__ = ["app"]

# Optional: Root health check (helps debugging on Vercel)
@app.get("/")
async def root():
    return {
        "status": "ok",
        "message": "FastAPI backend running on Vercel",
        "routes": ["health", "stream", "subscription"]
    }