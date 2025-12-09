"""
FastAPI application entry point
"""
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from jinja2 import Environment, FileSystemLoader
from pathlib import Path

from app.config import settings
from app.middleware.error_handler import setup_error_handlers
from app.features import register_features


def create_app() -> FastAPI:
    """Create and configure FastAPI application"""
    
    app = FastAPI(
        title="Excel Processing Service",
        description="Unified Excel data processing service with Feature-Sliced Design",
        version="2.0.0"
    )
    
    # Setup error handlers
    setup_error_handlers(app)
    
    # Mount static files
    static_path = Path("static")
    if static_path.exists():
        app.mount("/static", StaticFiles(directory="static"), name="static")
    
    # Setup templates
    templates_path = Path("templates")
    if templates_path.exists():
        env = Environment(loader=FileSystemLoader(str(templates_path)))
        
        # Add url_for function to template globals for static files
        def url_for(endpoint: str, **values) -> str:
            """URL builder for templates (compatible with Flask's url_for)"""
            if endpoint == 'static':
                filename = values.get('filename', '')
                return f"/static/{filename}"
            # For other endpoints, use request.url_for if needed
            return "#"
        
        env.globals['url_for'] = url_for
        
        @app.get("/", response_class=HTMLResponse)
        async def index(request: Request):
            """Main page with Persian UI"""
            template = env.get_template("index.html")
            return HTMLResponse(content=template.render(request=request))
    
    # Register all feature routers
    register_features(app)
    
    return app


# Create app instance for uvicorn
app = create_app()

