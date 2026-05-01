from flask import Flask
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from flask_bcrypt import Bcrypt
from config import Config
from apscheduler.schedulers.background import BackgroundScheduler
import atexit

# Initialize extensions
db = SQLAlchemy()
jwt = JWTManager()
bcrypt = Bcrypt()

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Initialize extensions
    db.init_app(app)
    jwt.init_app(app)
    bcrypt.init_app(app)
    CORS(app, resources={r"/api/*": {"origins": "*"}})

    # Register blueprints
    from routes.auth import auth_bp
    from routes.alerts import alerts_bp
    from routes.prices import prices_bp
    from routes.notifications import notifications_bp
    from routes.dashboard import dashboard_bp

    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(alerts_bp, url_prefix='/api/alerts')
    app.register_blueprint(prices_bp, url_prefix='/api/prices')
    app.register_blueprint(notifications_bp, url_prefix='/api/notifications')
    app.register_blueprint(dashboard_bp, url_prefix='/api/dashboard')

    # Create tables
    with app.app_context():
        db.create_all()

    # Initialize scheduler
    scheduler = BackgroundScheduler()
    from services.price_checker import check_all_alerts
    scheduler.add_job(func=check_all_alerts, trigger="cron", hour=6, minute=0, id='daily_price_check')
    scheduler.start()
    atexit.register(lambda: scheduler.shutdown())

    @app.route('/')
    def home():
        return {
            "message": "FarmAlert API - Crop Price Alert System",
            "version": "1.0.0",
            "status": "running"
        }

    @app.route('/health')
    def health_check():
        return {"status": "healthy", "service": "FarmAlert API"}

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, host='0.0.0.0', port=5000)
