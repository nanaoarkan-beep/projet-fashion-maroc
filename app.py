from flask import Flask

from config import Config
from models import db
from routes.dashboard import dashboard_bp
from routes.livraisons import livraisons_bp


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)

    app.register_blueprint(dashboard_bp)
    app.register_blueprint(livraisons_bp, url_prefix="/livraisons")

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
