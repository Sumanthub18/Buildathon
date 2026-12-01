from flask import Flask, jsonify
from flask_cors import CORS

from config import Config
from routes import register_blueprints
from services import DeliveryService, DonationService, MatchingService


def create_app() -> Flask:
    """Create and configure the Food Rescue Connect Flask application."""
    app = Flask(__name__)
    app.config.from_object(Config)
    CORS(app, resources={r"/api/*": {"origins": app.config["CORS_ORIGINS"]}})

    donation_service = DonationService()
    matching_service = MatchingService(donation_service)
    delivery_service = DeliveryService(matching_service)

    app.extensions["donation_service"] = donation_service
    app.extensions["matching_service"] = matching_service
    app.extensions["delivery_service"] = delivery_service

    register_blueprints(app)

    @app.get("/api/health")
    def health_check():
        """Return API health status."""
        return jsonify({"status": "ok", "service": "Food Rescue Connect"}), 200

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=app.config["PORT"], debug=app.config["DEBUG"])
