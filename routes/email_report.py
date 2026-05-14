from flask import Blueprint, request, jsonify
from flask_jwt_extended import get_jwt_identity
from utils.jwt_helper import jwt_required_json
from utils.mail_helper import send_prediction_email
from models.user import get_user_by_email

email_bp = Blueprint("email", __name__)

@email_bp.route("/send-report", methods=["POST"])
@jwt_required_json
def send_report():
    try:
        data       = request.get_json()
        user_email = get_jwt_identity()
        user_info  = get_user_by_email(user_email)

        if not user_info:
            return jsonify({"error": "User not found"}), 404

        user_name, email = user_info
        ticker = data.get("ticker")
        result = data.get("result")

        if not ticker or not result:
            return jsonify({"error": "Missing ticker or result"}), 400

        send_prediction_email(email, user_name, ticker, result)
        return jsonify({"message": f"Report sent to {email} successfully!"}), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500