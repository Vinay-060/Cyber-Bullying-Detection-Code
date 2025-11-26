from flask import request, jsonify, render_template, redirect, url_for, flash
from flask_login import login_required, current_user
from models import User, Follow
from app import app, db
import logging

logger = logging.getLogger(__name__)

@app.route('/follow/<username>', methods=['POST'])
@login_required
def follow_user(username):
    """Follow a user"""
    try:
        user = User.query.filter_by(username=username).first()
        if not user:
            return jsonify({'success': False, 'error': 'User not found'}), 404
        
        if user.id == current_user.id:
            return jsonify({'success': False, 'error': 'Cannot follow yourself'}), 400
        
        if current_user.is_following(user):
            return jsonify({'success': False, 'error': 'Already following this user'}), 400
        
        # Create follow relationship
        follow = current_user.follow(user)
        db.session.commit()
        
        logger.info(f"{current_user.username} started following {user.username}")
        
        return jsonify({
            'success': True,
            'message': f'You are now following {user.username}',
            'followers_count': user.get_followers_count(),
            'following_count': current_user.get_following_count(),
            'is_following': True
        })
        
    except Exception as e:
        logger.error(f"Error following user: {e}")
        db.session.rollback()
        return jsonify({'success': False, 'error': 'Internal server error'}), 500

@app.route('/unfollow/<username>', methods=['POST'])
@login_required
def unfollow_user(username):
    """Unfollow a user"""
    try:
        user = User.query.filter_by(username=username).first()
        if not user:
            return jsonify({'success': False, 'error': 'User not found'}), 404
        
        if not current_user.is_following(user):
            return jsonify({'success': False, 'error': 'Not following this user'}), 400
        
        # Remove follow relationship
        current_user.unfollow(user)
        db.session.commit()
        
        logger.info(f"{current_user.username} unfollowed {user.username}")
        
        return jsonify({
            'success': True,
            'message': f'You unfollowed {user.username}',
            'followers_count': user.get_followers_count(),
            'following_count': current_user.get_following_count(),
            'is_following': False
        })
        
    except Exception as e:
        logger.error(f"Error unfollowing user: {e}")
        db.session.rollback()
        return jsonify({'success': False, 'error': 'Internal server error'}), 500

@app.route('/followers/<username>')
def followers_list(username):
    """Show followers list"""
    user = User.query.filter_by(username=username).first()
    if not user:
        flash('User not found', 'error')
        return redirect(url_for('feed'))
    
    followers = user.get_followers()
    
    # Add follow status for current user
    followers_data = []
    for follower in followers:
        followers_data.append({
            'user': follower,
            'is_following': current_user.is_authenticated and current_user.is_following(follower),
            'is_self': current_user.is_authenticated and current_user.id == follower.id
        })
    
    return render_template('followers.html', 
                         target_user=user, 
                         followers_data=followers_data,
                         is_own_profile=current_user.is_authenticated and current_user.id == user.id)

@app.route('/following/<username>')
def following_list(username):
    """Show following list"""
    user = User.query.filter_by(username=username).first()
    if not user:
        flash('User not found', 'error')
        return redirect(url_for('feed'))
    
    following = user.get_following()
    
    # Add follow status for current user
    following_data = []
    for followed_user in following:
        following_data.append({
            'user': followed_user,
            'is_following': current_user.is_authenticated and current_user.is_following(followed_user),
            'is_self': current_user.is_authenticated and current_user.id == followed_user.id
        })
    
    return render_template('following.html', 
                         target_user=user, 
                         following_data=following_data,
                         is_own_profile=current_user.is_authenticated and current_user.id == user.id)

@app.route('/discover_users')
@login_required
def discover_users():
    """Discover new users to follow"""
    # Get users not followed by current user, ordered by reputation
    followed_ids = [f.followed_id for f in current_user.followed]
    followed_ids.append(current_user.id)  # Exclude self
    
    suggested_users = User.query.filter(~User.id.in_(followed_ids))\
                                .order_by(User.reputation_score.desc())\
                                .limit(20).all()
    
    users_data = []
    for user in suggested_users:
        users_data.append({
            'user': user,
            'followers_count': user.get_followers_count(),
            'posts_count': len(user.posts),
            'mutual_followers': get_mutual_followers_count(current_user, user)
        })
    
    return render_template('discover_users.html', users_data=users_data)

def get_mutual_followers_count(user1, user2):
    """Get count of mutual followers between two users"""
    user1_followers = set([f.follower_id for f in user1.followers])
    user2_followers = set([f.follower_id for f in user2.followers])
    return len(user1_followers.intersection(user2_followers))

@app.route('/api/follow_status/<username>')
@login_required
def api_follow_status(username):
    """Get follow status for a user"""
    try:
        user = User.query.filter_by(username=username).first()
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        return jsonify({
            'is_following': current_user.is_following(user),
            'followers_count': user.get_followers_count(),
            'following_count': user.get_following_count(),
            'can_follow': user.id != current_user.id
        })
        
    except Exception as e:
        logger.error(f"Error getting follow status: {e}")
        return jsonify({'error': 'Internal server error'}), 500

def init_follow_routes():
    """Initialize follow routes"""
    logger.info("Follow routes initialized")