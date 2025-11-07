from fastapi import FastAPI, Request, Query
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from typing import Optional
import uvicorn
import logging

from config import settings
from services.tinybird_service import tinybird_service
from services.gemini_service import gemini_service

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Educator Insights Dashboard",
    description="AI-powered insights from lecture recordings",
    version="1.0.0"
)

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Setup templates
templates = Jinja2Templates(directory="templates")


@app.get("/", response_class=HTMLResponse)
async def dashboard(request: Request):
    """Main dashboard page"""
    return templates.TemplateResponse("dashboard.html", {"request": request})


@app.get("/api/educators")
async def get_educators():
    """Get list of all educators"""
    try:
        educators = await tinybird_service.get_educators()
        return {
            "success": True,
            "educators": educators,
            "count": len(educators)
        }
    except Exception as e:
        logger.error(f"Error fetching educators: {e}")
        return {
            "success": False,
            "error": str(e),
            "educators": []
        }


@app.get("/api/data")
async def get_data(educator: Optional[str] = Query(None, description="Filter by educator email")):
    """Get lecture data, optionally filtered by educator"""
    try:
        data = await tinybird_service.get_data_by_educator(educator)
        return {
            "success": True,
            "data": data,
            "count": len(data),
            "educator": educator
        }
    except Exception as e:
        logger.error(f"Error fetching data: {e}")
        return {
            "success": False,
            "error": str(e),
            "data": []
        }


@app.get("/api/insights")
async def get_insights(educator: Optional[str] = Query(None, description="Filter by educator email")):
    """Generate AI insights for all educators or specific educator"""
    try:
        # Fetch data
        data = await tinybird_service.get_data_by_educator(educator)
        
        if not data:
            return {
                "success": False,
                "error": "No data found for the specified criteria",
                "insights": {}
            }
        
        # Generate insights based on educator filter
        if educator:
            logger.info(f"Generating insights for educator: {educator}")
            insights = await gemini_service.generate_educator_insights(educator, data)
        else:
            logger.info("Generating overview insights for all educators")
            insights = await gemini_service.generate_overview_insights(data)
        
        return {
            "success": True,
            "insights": insights,
            "educator": educator,
            "data_count": len(data)
        }
        
    except Exception as e:
        logger.error(f"Error generating insights: {e}")
        return {
            "success": False,
            "error": str(e),
            "insights": {}
        }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "Educator Insights Dashboard"
    }


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.app_host,
        port=settings.app_port,
        reload=True
    )
