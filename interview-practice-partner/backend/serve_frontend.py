"""
Simple server to serve both the API and frontend together
Run this instead of main.py for an all-in-one solution
"""
import os
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from main import app as api_app

# Create main app that includes API
app = api_app

# Serve static files
app.mount("/static", StaticFiles(directory="../frontend/static"), name="static")

# Serve the main HTML file
@app.get("/")
async def serve_frontend():
    return FileResponse("../frontend/templates/index.html")

if __name__ == "__main__":
    import uvicorn
    print("=" * 60)
    print("Interview Practice Partner - All-in-One Server")
    print("=" * 60)
    print("")
    print("🌐 Frontend: http://localhost:8001")
    print("📚 API Docs: http://localhost:8001/docs")
    print("")
    print("Press Ctrl+C to stop")
    print("=" * 60)
    uvicorn.run(app, host="0.0.0.0", port=8001)
