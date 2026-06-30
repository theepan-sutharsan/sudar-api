from functools import wraps
from flask import jsonify
from flask_jwt_extended import verify_jwt_in_request, current_user

def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        verify_jwt_in_request()
        if current_user == None:
            return jsonify({"error": "User not found."}), 401
        return fn(*args, **kwargs)
    return wrapper
