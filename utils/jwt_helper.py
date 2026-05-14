from flask_jwt_extended import verify_jwt_in_request
from functools import wraps
from flask import jsonify

def jwt_required_json(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        try:
            verify_jwt_in_request()
            return fn(*args, **kwargs)
        except Exception as e:
            return jsonify({"error": "Unauthorized", "message": str(e)}), 401
    return wrapper