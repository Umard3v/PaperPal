"""
Authentication routes for user login, registration, and profile management
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from auth import AuthService, SessionManager

# Create blueprint for authentication routes
auth_bp = Blueprint('auth', __name__, url_prefix='/auth')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """User login page"""
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        username_or_email = request.form.get('username_or_email', '').strip()
        password = request.form.get('password', '')
        remember_me = request.form.get('remember_me') == 'on'
        
        if not username_or_email or not password:
            flash('Please enter both username/email and password.', 'error')
            return render_template('auth/login.html')
        
        success, user, message = AuthService.authenticate_user(username_or_email, password)
        
        if success:
            login_user(user, remember=remember_me)
            flash(f'Welcome back, {user.first_name or user.username}!', 'success')
            
            # Redirect to next page or home
            next_page = request.args.get('next')
            if next_page and next_page.startswith('/'):
                return redirect(next_page)
            return redirect(url_for('index'))
        else:
            flash(message, 'error')
    
    return render_template('auth/login.html')

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """User registration page"""
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        first_name = request.form.get('first_name', '').strip()
        last_name = request.form.get('last_name', '').strip()
        
        # Validation
        errors = []
        
        if not username or len(username) < 3:
            errors.append('Username must be at least 3 characters long.')
        
        if not email or '@' not in email:
            errors.append('Please enter a valid email address.')
        
        if not password or len(password) < 6:
            errors.append('Password must be at least 6 characters long.')
        
        if password != confirm_password:
            errors.append('Passwords do not match.')
        
        if errors:
            for error in errors:
                flash(error, 'error')
            return render_template('auth/register.html')
        
        # Create user
        success, message = AuthService.create_user(
            username=username,
            email=email,
            password=password,
            first_name=first_name or None,
            last_name=last_name or None
        )
        
        if success:
            flash('Account created successfully! Please log in.', 'success')
            return redirect(url_for('auth.login'))
        else:
            flash(message, 'error')
    
    return render_template('auth/register.html')

@auth_bp.route('/logout')
@login_required
def logout():
    """User logout"""
    logout_user()
    SessionManager.clear_user_preferences()
    flash('You have been logged out successfully.', 'info')
    return redirect(url_for('index'))

@auth_bp.route('/profile')
@login_required
def profile():
    """User profile page"""
    stats = AuthService.get_user_stats(current_user.id)
    return render_template('auth/profile.html', user=current_user, stats=stats)

@auth_bp.route('/profile/edit', methods=['GET', 'POST'])
@login_required
def edit_profile():
    """Edit user profile"""
    if request.method == 'POST':
        first_name = request.form.get('first_name', '').strip()
        last_name = request.form.get('last_name', '').strip()
        email = request.form.get('email', '').strip()
        
        # Validation
        if not email or '@' not in email:
            flash('Please enter a valid email address.', 'error')
            return render_template('auth/edit_profile.html', user=current_user)
        
        success, message = AuthService.update_user_profile(
            current_user.id,
            first_name=first_name or None,
            last_name=last_name or None,
            email=email
        )
        
        if success:
            flash(message, 'success')
            return redirect(url_for('auth.profile'))
        else:
            flash(message, 'error')
    
    return render_template('auth/edit_profile.html', user=current_user)

@auth_bp.route('/change-password', methods=['GET', 'POST'])
@login_required
def change_password():
    """Change user password"""
    if request.method == 'POST':
        current_password = request.form.get('current_password', '')
        new_password = request.form.get('new_password', '')
        confirm_password = request.form.get('confirm_password', '')
        
        # Validation
        errors = []
        
        if not current_password:
            errors.append('Please enter your current password.')
        
        if not new_password or len(new_password) < 6:
            errors.append('New password must be at least 6 characters long.')
        
        if new_password != confirm_password:
            errors.append('New passwords do not match.')
        
        if errors:
            for error in errors:
                flash(error, 'error')
            return render_template('auth/change_password.html')
        
        success, message = AuthService.change_password(
            current_user.id,
            current_password,
            new_password
        )
        
        if success:
            flash(message, 'success')
            return redirect(url_for('auth.profile'))
        else:
            flash(message, 'error')
    
    return render_template('auth/change_password.html')

@auth_bp.route('/dashboard')
@login_required
def dashboard():
    """User dashboard with personal library overview"""
    from models import PaperRepository, CategoryRepository
    
    # Get user's papers and statistics
    user_papers = PaperRepository.get_all_papers(user_id=current_user.id)
    categories = CategoryRepository.get_all_categories()
    
    # Calculate statistics
    total_papers = len(user_papers)
    recent_papers = user_papers[:5]  # Last 5 papers
    
    # Category distribution
    category_counts = {}
    for paper in user_papers:
        if paper.category:
            category_name = paper.category.name
            category_counts[category_name] = category_counts.get(category_name, 0) + 1
    
    # Recent searches
    recent_searches = SessionManager.get_recent_searches()
    
    stats = {
        'total_papers': total_papers,
        'categories_used': len(category_counts),
        'recent_papers': recent_papers,
        'category_distribution': category_counts,
        'recent_searches': recent_searches[:3]  # Show last 3 searches
    }
    
    return render_template('auth/dashboard.html', stats=stats, user=current_user)