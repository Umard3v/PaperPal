import os
import logging
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase
from werkzeug.middleware.proxy_fix import ProxyFix

# Set up logging
logging.basicConfig(level=logging.DEBUG)

class Base(DeclarativeBase):
    pass

db = SQLAlchemy(model_class=Base)

# Create the Flask app
app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "dev-secret-key-change-in-production")
app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_host=1)

# Database configuration - MySQL
# Default to MySQL on localhost:3307 with paperpal user (no password)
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

# Initialize database tables
def init_database():
    """Initialize database tables and default data"""
    try:
        with app.app_context():
            # Make sure to import the models here or their tables won't be created
            import models  # noqa: F401
            
            # Test the database connection first
            db.engine.connect()
            print("✓ Successfully connected to MySQL database!")
            
            # Create all tables
            db.create_all()
            print("✓ Database tables created/verified successfully!")
            
            # Initialize default categories
            models.init_default_categories()
            print("✓ Default categories initialized!")
            
            return True
            
    except Exception as e:
        print(f"✗ Database initialization failed: {e}")
        print(f"\nDatabase URL: {app.config['SQLALCHEMY_DATABASE_URI']}")
        print("\nPlease check:")
        print("1. MySQL is running on localhost:3307")
        print("2. Database credentials are correct")
        print("3. 'paperpal' database exists")
        print("\nSee setup_mysql.md for detailed setup instructions.")
        return False

# Try to initialize database
db_initialized = init_database()

# Import authentication system
from auth import login_manager
login_manager.init_app(app)

# Add CORS support for React frontend
from flask_cors import CORS
CORS(app, 
     origins=["http://localhost:5173", "http://127.0.0.1:5173"],  # React dev server
     supports_credentials=True,
     allow_headers=["Content-Type", "Authorization"],
     methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"])

# Import and register blueprints
from auth_routes import auth_bp
from api_routes import api_bp

app.register_blueprint(auth_bp)
app.register_blueprint(api_bp)

# Add custom JSON encoder for template serialization
import json
from markupsafe import Markup

def safe_json_dumps(obj):
    """Safely serialize objects to JSON, handling any problematic values"""
    try:
        # Create a clean dictionary with only serializable values
        if isinstance(obj, dict):
            clean_obj = {}
            for key, value in obj.items():
                if value is None:
                    clean_obj[key] = None
                elif isinstance(value, (str, int, float, bool)):
                    clean_obj[key] = value
                elif isinstance(value, list):
                    clean_obj[key] = [item for item in value if isinstance(item, (str, int, float, bool))]
                else:
                    clean_obj[key] = str(value) if value else ''
            return json.dumps(clean_obj)
        else:
            return json.dumps(obj)
    except (TypeError, ValueError) as e:
        app.logger.error(f"JSON serialization error: {e}")
        # Return a minimal valid JSON object
        return json.dumps({'title': str(obj.get('title', 'Unknown')) if isinstance(obj, dict) else 'Unknown'})

# Add the filter to Jinja2 environment
app.jinja_env.filters['safe_json'] = safe_json_dumps

# Import routes after app creation to avoid circular imports
from routes import *

if __name__ == '__main__':
    print("\n" + "="*50)
    print("PaperPal Research Management System")
    print("="*50)
    print(f"Server starting on http://localhost:5000")
    print(f"React frontend available at: http://localhost:5173")
    print(f"API endpoints available at: http://localhost:5000/api/*")
    print("="*50 + "\n")
    
    try:
        app.run(host='0.0.0.0', port=5000, debug=True)
    except Exception as e:
        print(f"Error starting server: {e}")
