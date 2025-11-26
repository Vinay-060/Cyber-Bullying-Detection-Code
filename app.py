from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, session
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import os
from datetime import datetime
import logging

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here-change-in-production'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///instagram_app.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Configure persistent login (30 days)
from datetime import timedelta
app.config['REMEMBER_COOKIE_DURATION'] = timedelta(days=30)
app.config['REMEMBER_COOKIE_SECURE'] = False  # Set to True in production with HTTPS
app.config['REMEMBER_COOKIE_HTTPONLY'] = True

# Initialize extensions
db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Please log in to access this page.'
login_manager.login_message_category = 'info'

# Create upload directory if it doesn't exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Import models after db initialization
from models import User, Post, Comment

# Import route modules
import auth
import posts
import profiles
import comments
import follows
from reputation_system import get_reputation_leaderboard
import error_handling

def init_database():
    """Initialize database with tables"""
    try:
        db.create_all()
        logger.info("Database tables created successfully")
    except Exception as e:
        logger.error(f"Error creating database tables: {e}")

def create_sample_user():
    """Create a sample user for testing"""
    try:
        existing_user = User.query.filter_by(username='testuser').first()
        if not existing_user:
            sample_user = User(
                username='testuser',
                email='test@example.com',
                password_hash=generate_password_hash('password123'),
                reputation_score=50.0
            )
            db.session.add(sample_user)
            db.session.commit()
            logger.info("Sample user created: testuser / password123")
    except Exception as e:
        logger.error(f"Error creating sample user: {e}")

# API Routes
@app.route('/api/user/<username>')
def api_user_profile(username):
    """API endpoint to get user profile data"""
    try:
        user = User.query.filter_by(username=username).first()
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        post_count = Post.query.filter_by(user_id=user.id).count()
        comment_count = Comment.query.filter_by(user_id=user.id).count()
        
        return jsonify({
            'username': user.username,
            'reputation_score': user.reputation_score,
            'post_count': post_count,
            'comment_count': comment_count,
            'member_since': user.created_at.isoformat()
        })
    except Exception as e:
        logger.error(f"Error in API user profile: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/leaderboard')
def api_leaderboard():
    """API endpoint to get reputation leaderboard"""
    try:
        limit = request.args.get('limit', 10, type=int)
        leaderboard = get_reputation_leaderboard(limit)
        
        return jsonify({
            'leaderboard': leaderboard,
            'total_users': User.query.count()
        })
    except Exception as e:
        logger.error(f"Error in API leaderboard: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/stats')
def api_stats():
    """API endpoint to get general app statistics"""
    try:
        stats = {
            'total_users': User.query.count(),
            'total_posts': Post.query.count(),
            'total_comments': Comment.query.count(),
            'average_reputation': db.session.query(db.func.avg(User.reputation_score)).scalar() or 0.0
        }
        
        return jsonify(stats)
    except Exception as e:
        logger.error(f"Error in API stats: {e}")
        return jsonify({'error': 'Internal server error'}), 500



@app.route('/welcome')
def welcome():
    """Welcome page for new users"""
    return render_template('welcome.html')



# Error handlers
@app.errorhandler(404)
def not_found_error(error):
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return render_template('500.html'), 500

@app.errorhandler(413)
def too_large(error):
    flash('File too large. Maximum size is 16MB.', 'error')
    return redirect(request.url)

if __name__ == '__main__':
    with app.app_context():
        init_database()
        create_sample_user()
        
        # Initialize route modules
        auth.init_auth_routes()
        posts.init_post_routes()
        profiles.init_profile_routes()
        comments.init_comment_routes()
        follows.init_follow_routes()
        error_handling.init_error_handling()
        
    app.run(debug=True)