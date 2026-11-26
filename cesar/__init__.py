"""Factoría de la aplicación web."""

from flask import Flask, Response, render_template
from werkzeug.exceptions import RequestEntityTooLarge

from .web import bp


def create_app(test_config: dict | None = None) -> Flask:
    app = Flask(__name__)
    app.config.from_mapping(
        MAX_CONTENT_LENGTH=256 * 1024,
        MAX_FORM_MEMORY_SIZE=256 * 1024,
        MAX_FORM_PARTS=10,
        MAX_TEXT_LENGTH=10_000,
    )
    if test_config is not None:
        app.config.update(test_config)
    app.register_blueprint(bp)

    @app.errorhandler(RequestEntityTooLarge)
    def request_too_large(error: RequestEntityTooLarge) -> tuple[str, int]:
        return render_template("error.html"), 413

    @app.after_request
    def response_headers(response: Response) -> Response:
        response.headers["Cache-Control"] = "no-store"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; script-src 'none'; style-src 'self'; "
            "object-src 'none'; base-uri 'none'; frame-ancestors 'none'; "
            "form-action 'self'"
        )
        return response

    return app
