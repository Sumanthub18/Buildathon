
from flask import Flask, jsonify
from flask_cors import CORS

from config import get_supabase

from routes.donation_routes import donation_bp
from routes.request_routes import request_bp
from routes.matching_routes import matching_bp
from routes.volunteer_routes import volunteer_bp
from routes.tracking_routes import tracking_bp


app = Flask(__name__)
CORS(app)

# Register all API blueprints
app.register_blueprint(donation_bp)
app.register_blueprint(request_bp)
app.register_blueprint(matching_bp)
app.register_blueprint(volunteer_bp)
app.register_blueprint(tracking_bp)


# Home route
@app.route("/")
def home():
    return jsonify({
        "message": "Welcome to Food Rescue Connect API!",
        "status": "Running"
    })


# Health check
@app.route("/api/health")
def health_check():
    return jsonify({
        "success": True,
        "message": "Food Rescue Connect Backend is working"
    })


# Database connection check
@app.route("/api/database-status")
def database_status():
    try:
        get_supabase()
        return jsonify({
            "success": True,
            "message": "Supabase client initialized"
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "message": str(e)
        }), 503


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )
