from flask import Flask, jsonify


def create_app(config=None):
    app = Flask(__name__)

    if config is None:
        from app.config import load_config
        config = load_config()

    app.config.update(config)

    @app.route("/health", methods=["GET"])
    def health():
        if app.config.get("HEALTH_MODE", "healthy") == "fail":
            return jsonify({
                "status": "unhealthy"
            }), 500

        return jsonify({
            "status": "healthy"
        }), 200

    @app.route("/version", methods=["GET"])
    def version():
        return jsonify({
            "version": app.config["VERSION"]
        }), 200

    return app