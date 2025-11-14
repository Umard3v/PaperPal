"""
Authentication system with Flask-Login
"""

import os
from flask import redirect, url_for, flash, request, session
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from flask_login import LoginManager

# Initialize Flask-Login
login_manager = LoginManager()
login_manager.login_view = 'auth.login'
login_manager.login_message = 'Please log in to access this page.'
login_manager.login_message_category = 'info'

@login_manager.user_loader
def load_user(user_id):
    """Load user by ID for Flask-Login"""
    # Import User here to avoid circular import at module level
    from models import User
    return User.query.get(int(user_id))


class AuthService:
    """Service for authentication operations"""
    
    @staticmethod
    def create_user(username: str, email: str, password: str, 
                   first_name: str = None, last_name: str = None):
        """Create a new user account"""
        try:
            from app import db
            from models import User
            # Check if username or email already exists
            existing_user = User.query.filter(
                (User.username == username) | (User.email == email)
            ).first()
            
            if existing_user:
                if existing_user.username == username:
                    return False, "Username already exists"
                else:
                    return False, "Email already registered"
            
            # Create new user
            user = User(
                username=username,
                email=email,
                password_hash=generate_password_hash(password),
                first_name=first_name,
                last_name=last_name
            )
            
            db.session.add(user)
            db.session.commit()
            
            return True, "Account created successfully"
            
        except Exception as e:
            db.session.rollback()
            return False, f"Error creating account: {str(e)}"
    
    @staticmethod
    def authenticate_user(username_or_email: str, password: str):
        """Authenticate user login"""
        try:
            from models import User
            # Find user by username or email
            user = User.query.filter(
                (User.username == username_or_email) | (User.email == username_or_email)
            ).first()
            
            if not user:
                return False, None, "Invalid username/email or password"
            
            if not user.is_active:
                return False, None, "Account is deactivated"
            
            if not check_password_hash(user.password_hash, password):
                return False, None, "Invalid username/email or password"
            
            return True, user, "Login successful"
            
        except Exception as e:
            return False, None, f"Error during login: {str(e)}"
    
    @staticmethod
    def update_user_profile(user_id: int, **kwargs):
        """Update user profile information"""
        try:
            from app import db
            from models import User
            user = User.query.get(user_id)
            if not user:
                return False, "User not found"
            
            # Update allowed fields
            allowed_fields = ['first_name', 'last_name', 'email']
            for field, value in kwargs.items():
                if field in allowed_fields and value is not None:
                    setattr(user, field, value)
            
            db.session.commit()
            return True, "Profile updated successfully"
            
        except Exception as e:
            db.session.rollback()
            return False, f"Error updating profile: {str(e)}"
    
    @staticmethod
    def change_password(user_id: int, current_password: str, new_password: str):
        """Change user password"""
        try:
            from app import db
            from models import User
            user = User.query.get(user_id)
            if not user:
                return False, "User not found"
            
            if not check_password_hash(user.password_hash, current_password):
                return False, "Current password is incorrect"
            
            user.password_hash = generate_password_hash(new_password)
            db.session.commit()
            
            return True, "Password changed successfully"
            
        except Exception as e:
            db.session.rollback()
            return False, f"Error changing password: {str(e)}"
    
    @staticmethod
    def get_user_stats(user_id: int) -> dict:
        """Get user statistics"""
        try:
            from app import db
            from models import ResearchPaper, SearchHistory, User
            
            user = User.query.get(user_id)
            if not user:
                return {}
            
            paper_count = ResearchPaper.query.filter_by(user_id=user_id).count()
            search_count = SearchHistory.query.filter_by(user_id=user_id).count()
            
            # Get papers by category
            category_stats = db.session.query(
                ResearchPaper.category_id, 
                db.func.count(ResearchPaper.id)
            ).filter_by(user_id=user_id).group_by(ResearchPaper.category_id).all()
            
            return {
                'total_papers': paper_count,
                'total_searches': search_count,
                'category_distribution': dict(category_stats),
                'member_since': user.created_at.strftime('%B %Y'),
                'full_name': f"{user.first_name or ''} {user.last_name or ''}".strip() or user.username
            }
            
        except Exception as e:
            return {'error': str(e)}

def login_required_with_message(f):
    """Custom login required decorator with custom message"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            flash('Please log in to access your personal research library.', 'info')
            return redirect(url_for('auth.login', next=request.url))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    """Decorator for admin-only routes"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            flash('Please log in to access this page.', 'error')
            return redirect(url_for('auth.login'))
        
        # Add admin check here if you have admin role in User model
        # For now, just check if user is active
        if not current_user.is_active:
            flash('Access denied.', 'error')
            return redirect(url_for('index'))
        
        return f(*args, **kwargs)
    return decorated_function

class SessionManager:
    """Manage user sessions and preferences"""
    
    @staticmethod
    def set_user_preference(key: str, value):
        """Set user preference in session"""
        if 'user_preferences' not in session:
            session['user_preferences'] = {}
        session['user_preferences'][key] = value
        session.modified = True
    
    @staticmethod
    def get_user_preference(key: str, default=None):
        """Get user preference from session"""
        return session.get('user_preferences', {}).get(key, default)
    
    @staticmethod
    def clear_user_preferences():
        """Clear all user preferences"""
        if 'user_preferences' in session:
            del session['user_preferences']
        session.modified = True
    
    @staticmethod
    def set_search_filters(filters: dict):
        """Store search filters in session"""
        session['search_filters'] = filters
        session.modified = True
    
    @staticmethod
    def get_search_filters() -> dict:
        """Get stored search filters"""
        return session.get('search_filters', {})
    
    @staticmethod
    def add_recent_search(query: str, libraries: list):
        """Add to recent searches"""
        if 'recent_searches' not in session:
            session['recent_searches'] = []
        
        # Add new search, remove duplicates, keep last 10
        recent = session['recent_searches']
        search_entry = {'query': query, 'libraries': libraries}
        
        # Remove if already exists
        recent = [s for s in recent if s.get('query') != query]
        
        # Add to beginning
        recent.insert(0, search_entry)
        
        # Keep only last 10
        session['recent_searches'] = recent[:10]
        session.modified = True
    
    @staticmethod
    def get_recent_searches() -> list:
        """Get recent searches"""
        return session.get('recent_searches', [])

# User model methods for Flask-Login will be handled by UserMixin