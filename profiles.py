from flask import render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from models import User, Post, Comment
from app import app, db
import logging

logger = logging.getLogger(__name__)

@app.route('/profile/<username>')
def profile(username):
    """Display user profile"""
    user = User.query.filter_by(username=username).first()
    if not user:
        flash('User not found', 'error')
        return redirect(url_for('feed'))
    
    # Get user's posts
    posts = Post.query.filter_by(user_id=user.id).order_by(Post.created_at.desc()).all()
    
    # Calculate profile statistics
    post_count = len(posts)
    comment_count = Comment.query.filter_by(user_id=user.id).count()
    
    # Get recent comments for activity display
    recent_comments = Comment.query.filter_by(user_id=user.id)\
                                  .order_by(Comment.created_at.desc())\
                                  .limit(5).all()
    
    profile_data = {
        'user': user,
        'posts': posts,
        'post_count': post_count,
        'comment_count': comment_count,
        'recent_comments': recent_comments,
        'is_own_profile': current_user.is_authenticated and current_user.id == user.id
    }
    
    return render_template('profile.html', **profile_data)

@app.route('/edit_profile', methods=['GET', 'POST'])
@login_required
def edit_profile():
    """Edit user profile"""
    if request.method == 'POST':
        # Get form data
        new_username = request.form.get('username', '').strip()
        new_email = request.form.get('email', '').strip().lower()
        
        # Validation
        errors = []
        
        if not new_username:
            errors.append('Username is required')
        elif new_username != current_user.username:
            # Check if username is already taken
            existing_user = User.query.filter_by(username=new_username).first()
            if existing_user:
                errors.append('Username already taken')
        
        if not new_email:
            errors.append('Email is required')
        elif new_email != current_user.email:
            # Check if email is already taken
            existing_user = User.query.filter_by(email=new_email).first()
            if existing_user:
                errors.append('Email already registered')
        
        if errors:
            for error in errors:
                flash(error, 'error')
            return render_template('edit_profile.html')
        
        try:
            # Update user information
            current_user.username = new_username
            current_user.email = new_email
            db.session.commit()
            
            logger.info(f"Profile updated for user: {current_user.username}")
            flash('Profile updated successfully', 'success')
            return redirect(url_for('profile', username=current_user.username))
            
        except Exception as e:
            logger.error(f"Error updating profile: {e}")
            db.session.rollback()
            flash('Error updating profile. Please try again.', 'error')
    
    return render_template('edit_profile.html')

@app.route('/reputation_history/<username>')
def reputation_history(username):
    """Display reputation history for a user"""
    user = User.query.filter_by(username=username).first()
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    # Get user's comments with toxicity scores
    comments = Comment.query.filter_by(user_id=user.id)\
                           .order_by(Comment.created_at.desc())\
                           .limit(50).all()
    
    reputation_data = []
    for comment in comments:
        reputation_data.append({
            'date': comment.created_at.strftime('%Y-%m-%d %H:%M'),
            'comment': comment.content[:100] + '...' if len(comment.content) > 100 else comment.content,
            'toxicity_score': comment.toxicity_score,
            'sentiment': comment.sentiment,
            'post_id': comment.post_id
        })
    
    return jsonify({
        'user': username,
        'current_reputation': user.reputation_score,
        'reputation_history': reputation_data
    })

@app.route('/users')
def users_list():
    """Display list of users who have commented - ranked by reputation"""
    # Get ONLY users who have made at least one comment
    users_with_comments = db.session.query(User)\
        .join(Comment, User.id == Comment.user_id)\
        .group_by(User.id)\
        .having(db.func.count(Comment.id) > 0)\
        .order_by(User.reputation_score.desc(), db.func.count(Comment.id).desc())\
        .all()
    
    users_data = []
    for user in users_with_comments:
        post_count = Post.query.filter_by(user_id=user.id).count()
        comment_count = Comment.query.filter_by(user_id=user.id).count()
        
        # Only add users who have actually commented
        if comment_count > 0:
            users_data.append({
                'user': user,
                'post_count': post_count,
                'comment_count': comment_count
            })
    
    return render_template('users_list.html', users_data=users_data)





def init_profile_routes():
    """Initialize profile routes"""
    logger.info("Profile routes initialized")