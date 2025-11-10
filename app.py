import os
import sys
import argparse
import logging
import random
import socket
from pathlib import Path
from flask import Flask, jsonify, send_from_directory, request

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger(__name__)

def create_app() -> Flask:
    """
    Flask application factory.
    Initializes the Flask app, registers blueprints, configures middleware,
    and sets up routes.
    """
    app = Flask(__name__)

    # Load configuration from environment variables
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', os.urandom(24))

    # Register blueprints here when available, e.g.:
    # from app.auth.routes import auth_bp
    # app.register_blueprint(auth_bp, url_prefix='/api/auth')

    # Middleware and error handlers can be configured here
    # For example, authentication middleware, logging, error handling

    @app.route('/')
    def serve_smoke_test():
        """
        Serve the smoke-test HTML file to verify UI rendering.
        """
        base_dir = Path(__file__).resolve().parent
        filename = 'test_index.html'
        file_path = base_dir / filename
        if not file_path.is_file():
            logger.error(f"Smoke test file '{filename}' not found in {base_dir}")
            return "Smoke test file not found.", 500
        return send_from_directory(base_dir, filename)

    @app.route('/api/health', methods=['GET'])
    def health_check():
        """
        Health check endpoint for automated monitoring.
        Returns JSON status.
        """
        return jsonify({"status": "ok"})

    # Additional global error handlers can be added here
    @app.errorhandler(404)
    def not_found_error(error):
        return jsonify({"error": "Resource not found"}), 404

    @app.errorhandler(500)
    def internal_error(error):
        logger.exception("Internal server error")
        return jsonify({"error": "Internal server error"}), 500

    return app

def find_free_port() -> int:
    """
    Find a free port on localhost by binding to port 0.
    """
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(('', 0))
        return s.getsockname()[1]

def parse_args():
    """
    Parse command line arguments for host and port.
    """
    parser = argparse.ArgumentParser(description="Run the Carpool Flask backend server.")
    parser.add_argument('--host', type=str, default='0.0.0.0',
                        help='Host IP address to listen on (default: 0.0.0.0)')
    parser.add_argument('--port', type=int,
                        help='Port number to listen on (default: env PREVIEW_SERVER_PORT or PORT or random free port)')
    return parser.parse_args()

app = create_app()

if __name__ == "__main__":
    args = parse_args()

    host = args.host

    # Determine port precedence: CLI arg > PREVIEW_SERVER_PORT > PORT > random free port
    port_env_vars = ['PREVIEW_SERVER_PORT', 'PORT']
    port = args.port
    if port is None:
        for env_var in port_env_vars:
            port_str = os.getenv(env_var)
            if port_str and port_str.isdigit():
                port = int(port_str)
                break
    if port is None:
        port = find_free_port()

    logger.info(f"Starting server on {host}:{port} (debug=False)")
    # Run with debug=False to avoid multiprocessing semaphore leaks
    app.run(host=host, port=port, debug=False)