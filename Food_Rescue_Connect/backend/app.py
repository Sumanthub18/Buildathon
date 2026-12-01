from flask import Flask, jsonify
from flask_cors import CORS
from werkzeug.exceptions import HTTPException

from config import Config
from routes import register_blueprints
from services import (
    AdminError,
    AdminService,
    AuthError,
    AuthService,
    DeliveryService,
    DonationService,
    MatchingService,
    NotificationError,
    NotificationService,
    ProfileError,
    ProfileService,
    SupabaseClientFactory,
    SupabaseConfigError,
)


def _register_error_handlers(app: Flask) -> None:
    """Register consistent JSON error handlers for HTTP and domain exceptions."""

    @app.errorhandler(SupabaseConfigError)
    def handle_supabase_config_error(exc: SupabaseConfigError):
        return jsonify({"error": str(exc)}), 503

    @app.errorhandler(AuthError)
    @app.errorhandler(ProfileError)
    @app.errorhandler(AdminError)
    @app.errorhandler(NotificationError)
    def handle_domain_error(exc):
        return jsonify({"error": exc.message}), exc.status_code

    @app.errorhandler(HTTPException)
    def handle_http_exception(exc: HTTPException):
        return jsonify({"error": exc.description}), exc.code or 500

    @app.errorhandler(Exception)
    def handle_unexpected_error(exc: Exception):
        app.logger.exception("Unhandled backend exception: %s", exc)
        return jsonify({"error": "Internal server error."}), 500


def create_app(supabase_factory: SupabaseClientFactory | None = None) -> Flask:
    """Create and configure the Food Rescue Connect Flask application."""
    app = Flask(__name__)
    app.config.from_object(Config)
    CORS(
        app,
        supports_credentials=True,
        resources={r"/api/*": {"origins": app.config["CORS_ORIGINS"]}},
    )

    factory = supabase_factory or SupabaseClientFactory(
        supabase_url=app.config["SUPABASE_URL"],
        supabase_key=app.config["SUPABASE_KEY"],
        service_role_key=app.config["SUPABASE_SERVICE_ROLE_KEY"],
    )

    notification_service = NotificationService(factory)
    donation_service = DonationService()
    matching_service = MatchingService(donation_service)
    delivery_service = DeliveryService(matching_service)

    app.extensions["supabase_factory"] = factory
    app.extensions["notification_service"] = notification_service
    app.extensions["admin_service"] = AdminService(
        factory, notification_service=notification_service
    )
    app.extensions["auth_service"] = AuthService(factory)
    app.extensions["profile_service"] = ProfileService(
        factory, notification_service=notification_service
    )
    app.extensions["donation_service"] = donation_service
    app.extensions["matching_service"] = matching_service
    app.extensions["delivery_service"] = delivery_service

    register_blueprints(app)
    _register_error_handlers(app)

    @app.get("/api/health")
    def health_check():
        """Return API health and Supabase configuration readiness status."""
        supabase_configured = bool(
            getattr(factory, "supabase_url", "") and getattr(factory, "supabase_key", "")
        )
        return jsonify(
            {
                "status": "ok",
                "service": "Food Rescue Connect",
                "supabase_configured": supabase_configured,
                "modules": [
                    "auth",
                    "profiles",
                    "admin",
                    "notifications",
                    "donations",
                    "requests",
                    "matching",
                    "volunteers",
                    "tracking",
                ],
            }
        ), 200

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=app.config["PORT"], debug=app.config["DEBUG"])
