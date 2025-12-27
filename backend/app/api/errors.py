"""Error handlers for API."""
from flask import jsonify

from app.api import api_bp


class APIError(Exception):
    """Base API error."""
    def __init__(self, message: str, status_code: int = 400, code: str = None, details: dict = None):
        self.message = message
        self.status_code = status_code
        self.code = code or "API_ERROR"
        self.details = details or {}
        super().__init__(self.message)


@api_bp.errorhandler(APIError)
def handle_api_error(error):
    """Handle API errors."""
    response = jsonify({
        "data": None,
        "error": {
            "code": error.code,
            "message": error.message,
            "details": error.details
        }
    })
    response.status_code = error.status_code
    return response


@api_bp.errorhandler(404)
def handle_not_found(error):
    """Handle 404 errors."""
    response = jsonify({
        "data": None,
        "error": {
            "code": "NOT_FOUND",
            "message": "Resource not found",
            "details": {}
        }
    })
    response.status_code = 404
    return response


@api_bp.errorhandler(500)
def handle_internal_error(error):
    """Handle 500 errors."""
    response = jsonify({
        "data": None,
        "error": {
            "code": "INTERNAL_ERROR",
            "message": "An internal error occurred",
            "details": {}
        }
    })
    response.status_code = 500
    return response


def register_error_handlers(app):
    """Register error handlers with Flask app."""
    app.register_error_handler(APIError, handle_api_error)
    app.register_error_handler(404, handle_not_found)
    app.register_error_handler(500, handle_internal_error)

