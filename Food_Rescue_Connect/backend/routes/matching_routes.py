from flask import Blueprint, current_app, jsonify

matching_bp = Blueprint("matches", __name__)


@matching_bp.get("")
def list_matches():
    """List all matched donation-request pairs."""
    service = current_app.extensions["matching_service"]
    return jsonify({"matches": service.list_matches()}), 200


@matching_bp.post("/run")
def run_matching():
    """Run matching between available donations and open recipient requests."""
    service = current_app.extensions["matching_service"]
    new_matches = service.find_matches()
    return jsonify({"created_matches": new_matches, "count": len(new_matches)}), 200


@matching_bp.get("/<match_id>")
def get_match(match_id: str):
    """Retrieve details for a specific match."""
    service = current_app.extensions["matching_service"]
    match = service.get_match(match_id)
    if not match:
        return jsonify({"error": "Match not found."}), 404
    return jsonify({"match": match}), 200
