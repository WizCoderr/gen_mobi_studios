"""
Main Entry Point for GenMobi.Studio Flask API
"""
import os
from flask import Flask, jsonify
from dotenv import load_dotenv

load_dotenv()

def create_app():
    app = Flask(__name__)

    @app.route("/", methods=["GET"])
    def health():
        return jsonify({"status": "ok", "message": "GenMobi.Studio API is live on port 8080"}), 200

    from api.routes.generate import generate_bp
    from api.routes.status import status_bp
    
    app.register_blueprint(generate_bp)
    app.register_blueprint(status_bp)

    return app

if __name__ == "__main__":
    app = create_app()
    port = int(os.getenv("PORT", 8080))
    # Using threaded=True to support multiple concurrent SSE connections and status polls
    app.run(host="0.0.0.0", port=port, debug=True, threaded=True)