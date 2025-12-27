"""Flask application factory."""
import logging
import uuid
from contextlib import contextmanager
from time import time

from flask import Flask, g, request
from flask_cors import CORS
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy

from app.config import Config

db = SQLAlchemy()
migrate = Migrate()


def create_app(config_class=Config):
    """Create and configure Flask application."""
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    CORS(app)

    # Configure logging
    configure_logging(app)

    # Register blueprints
    from app.api import api_bp
    app.register_blueprint(api_bp, url_prefix='/api')

    # Request logging middleware
    @app.before_request
    def before_request():
        g.request_id = str(uuid.uuid4())
        g.start_time = time()
        logger = logging.getLogger('app')
        logger.info(
            f"request_id={g.request_id} method={request.method} path={request.path}",
            extra={'request_id': g.request_id, 'method': request.method, 'path': request.path}
        )

    @app.after_request
    def after_request(response):
        duration = (time() - g.start_time) * 1000  # ms
        logger = logging.getLogger('app')
        logger.info(
            f"request_id={g.request_id} status={response.status_code} duration={duration:.2f}ms",
            extra={
                'request_id': g.request_id,
                'status': response.status_code,
                'duration_ms': duration
            }
        )
        return response

    # Global error handlers
    from app.api.errors import register_error_handlers
    register_error_handlers(app)

    return app


def configure_logging(app):
    """Configure structured logging."""
    import sys

    class StructuredFormatter(logging.Formatter):
        def format(self, record):
            log_data = {
                'timestamp': self.formatTime(record, self.datefmt),
                'level': record.levelname,
                'message': record.getMessage(),
            }
            # Add extra fields
            if hasattr(record, 'request_id'):
                log_data['request_id'] = record.request_id
            if hasattr(record, 'method'):
                log_data['method'] = record.method
            if hasattr(record, 'path'):
                log_data['path'] = record.path
            if hasattr(record, 'status'):
                log_data['status'] = record.status
            if hasattr(record, 'duration_ms'):
                log_data['duration_ms'] = record.duration_ms

            # Format as key=value for readability
            parts = [f"{k}={v}" for k, v in log_data.items()]
            return " ".join(parts)

    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(StructuredFormatter())
    handler.setLevel(logging.INFO)
    app.logger.addHandler(handler)
    app.logger.setLevel(logging.INFO)

    # Also configure root logger
    root_logger = logging.getLogger()
    root_logger.addHandler(handler)
    root_logger.setLevel(logging.INFO)

