"""Flask blueprint registration for Food Rescue Connect."""

from flask import Flask
from .donation_routes import donation_bp
from .request_routes import request_bp
from .matching_routes import matching_bp
from .volunteer_routes import volunteer_bp
from .tracking_routes import tracking_bp


def register_blueprints(app: Flask) -> None:
    """Register all API blueprints on the Flask application."""
    app.register_blueprint(donation_bp, url_prefix="/api/donations")
    app.register_blueprint(request_bp, url_prefix="/api/requests")
    app.register_blueprint(matching_bp, url_prefix="/api/matches")
    app.register_blueprint(volunteer_bp, url_prefix="/api/volunteers")
    app.register_blueprint(tracking_bp, url_prefix="/api/tracking")
