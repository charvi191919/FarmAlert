from flask import Flask, jsonify
from flask_cors import CORS
from config import Config
from extensions import db, jwt, bcrypt
from apscheduler.schedulers.background import BackgroundScheduler
import atexit
from dotenv import load_dotenv
import os

# Load environment variables from .env file
load_dotenv()

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Initialize extensions
    db.init_app(app)
    jwt.init_app(app)
    bcrypt.init_app(app)
    CORS(app, resources={r"/api/*": {"origins": "*"}})

    # JWT error handlers
    @jwt.invalid_token_loader
    def invalid_token_callback(error):
        print(f"❌ JWT Invalid Token Error: {error}")
        return jsonify({'error': f'Invalid token: {error}'}), 401

    @jwt.unauthorized_loader
    def missing_token_callback(error):
        print(f"❌ JWT Missing Token Error: {error}")
        return jsonify({'error': f'Missing or malformed token: {error}'}), 401

    @jwt.expired_token_loader
    def expired_token_callback(jwt_header, jwt_data):
        print(f"❌ JWT Expired Token")
        return jsonify({'error': 'Token has expired'}), 401

    @jwt.revoked_token_loader
    def revoked_token_callback(jwt_header, jwt_data):
        print(f"❌ JWT Revoked Token")
        return jsonify({'error': 'Token has been revoked'}), 401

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
