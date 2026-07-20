"""FastAPI application for the Personal Finance Assistant."""
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import uvicorn

from finance_assistant.api.routes import router as api_router

app = FastAPI(title="Personal Finance Assistant", version="0.1.0")

# Mount static files
app.mount("/static", StaticFiles(directory="finance_assistant/dashboard/static"), name="static")

# Templates
templates = Jinja2Templates(directory="finance_assistant/dashboard/templates")

# Include API routes
app.include_router(api_router, prefix="/api")


@app.get("/")
async def dashboard():
    """Serve the main dashboard page."""
    return templates.TemplateResponse("dashboard.html", {"request": {}})


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)