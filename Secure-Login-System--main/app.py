from flask import Flask
from config import Config
from models import db, login_manager
from flask_wtf.csrf import CSRFProtect
from flask_bcrypt import Bcrypt

csrf = CSRFProtect()
bcrypt = Bcrypt()

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)
    bcrypt.init_app(app)

    with app.app_context():
        import routes # Load routes
        db.create_all()

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)
