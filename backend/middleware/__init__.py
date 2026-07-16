"""
Application-wide middleware: security headers and basic input
sanitation hooks. Registered in app.py via register_middleware(app).
"""
from flask import request, abort


def register_middleware(app):

    @app.after_request
    def set_security_headers(response):
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        return response

    @app.before_request
    def reject_oversized_payloads():
        # Extra guard on top of MAX_CONTENT_LENGTH for clearer error messages
        cl = request.content_length
        if cl and cl > app.config["MAX_CONTENT_LENGTH"]:
            abort(413, description="Payload too large")
