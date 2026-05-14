from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token
from models.user import register_user, verify_user

auth_bp = Blueprint("auth", __name__)

@auth_bp.route("/register", methods=["POST"])
def register():
    data     = request.get_json()
    name     = data.get("name", "").strip()
    email    = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not name or not email or not password:
        return jsonify({"error": "All fields are required"}), 400
    if len(password) < 6:
        return jsonify({"error": "Password must be at least 6 characters"}), 400

    success, message = register_user(name, email, password)
    if not success:
        return jsonify({"error": message}), 409
    return jsonify({"message": message}), 201


@auth_bp.route("/login", methods=["POST"])
def login():
    data     = request.get_json()
    email    = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not email or not password:
        return jsonify({"error": "Email and password required"}), 400

    success, result = verify_user(email, password)
    if not success:
        return jsonify({"error": result}), 401

    token = create_access_token(identity=email)
    return jsonify({
        "message": "Login successful",
        "access_token": token,
        "name": result
    }), 200