#!/usr/bin/env python3
"""
Simple server runner to avoid circular import issues
"""

import os
import sys

# Add the current directory to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def create_app():
    """Create and configure the Flask app"""
    
    # Import Flask core
    from flask import Flask
    from flask_sqlalchemy import SQLAlchemy
    from sqlalchemy.orm import DeclarativeBase
    from werkzeug.middleware.proxy_fix import ProxyFix
    from flask_cors import CORS
    
    class Base(DeclarativeBase):
        pass
    
    db = SQLAlchemy(model_class=Base)
    
    # Create the Flask app
    app = Flask(__name__)
    app.secret_key = os.environ.get("SESSION_SECRET", "dev-secret-key-change-in-production")
    app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_host=1)
    
    # Database configuration - MySQL
    default_mysql_url = "mysql+pymysql://paperpal@localhost:3307/paperpal?charset=utf8mb4"
    app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("DATABASE_URL", default_mysql_url)
    app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
        "pool_recycle": 300,
        "pool_pre_ping": True,
        "pool_timeout": 20,
        "pool_size": 10,
        "max_overflow": 20
    }
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    
    # Configure upload folder
    app.config['UPLOAD_FOLDER'] = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'uploads')
    app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
    
    # Initialize the app with the extension
    db.init_app(app)
    
    # Ensure upload directory exists
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    
    # Initialize database inside app context
    with app.app_context():
        try:
            # Test the database connection first
            db.engine.connect()
            print("✓ Successfully connected to MySQL database!")
            
            # Import models after db is initialized
            import models
            
            # Create all tables
            db.create_all()
            print("✓ Database tables created/verified successfully!")
            
            # Initialize default categories
            try:
                models.init_default_categories()
                print("✓ Default categories initialized!")
            except Exception as e:
                print(f"Warning: Could not initialize categories: {e}")
                
        except Exception as e:
            print(f"✗ Database initialization failed: {e}")
            print(f"\\nDatabase URL: {app.config['SQLALCHEMY_DATABASE_URI']}")
    
    # Add CORS support for React frontend
    CORS(app, 
         origins=["http://localhost:5173", "http://127.0.0.1:5173"],
         supports_credentials=True,
         allow_headers=["Content-Type", "Authorization"],
         methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"])
    
    # Initialize authentication
    from flask_login import LoginManager
    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Please log in to access this page.'
    login_manager.login_message_category = 'info'
    
    @login_manager.user_loader
    def load_user(user_id):
        """Load user by ID for Flask-Login"""
        from models import User
        return User.query.get(int(user_id))
    
    # Register blueprints after everything is initialized
    from auth_routes import auth_bp
    from api_routes import api_bp
    
    app.register_blueprint(auth_bp)
    app.register_blueprint(api_bp)
    
    # Import routes after blueprints are registered
    try:
        import routes
    except ImportError:
        print("Warning: Could not import routes")
    
    return app

if __name__ == '__main__':
    print("\\n" + "="*50)
    print("PaperPal Research Management System")
    print("="*50)
    print(f"Server starting on http://localhost:5000")
    print(f"React frontend available at: http://localhost:5173")
    print(f"API endpoints available at: http://localhost:5000/api/*")
    print("="*50 + "\\n")
    
    app = create_app()
    
    try:
        app.run(host='0.0.0.0', port=5000, debug=True, use_reloader=False)
    except Exception as e:
        print(f"Error starting server: {e}")