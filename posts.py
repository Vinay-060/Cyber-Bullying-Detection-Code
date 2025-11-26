from flask import render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from models import User, Post, Comment
from app import app, db
import os
import uuid
import logging

logger = logging.getLogger(__name__)

ALLOWED_IMAGE_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
ALLOWED_VIDEO_EXTENSIONS = {'mp4', 'webm', 'mov', 'avi', 'mkv'}

def allowed_file(filename, file_type='image'):
    """Check if file extension is allowed"""
    if '.' not in filename:
        return False
    
    ext = filename.rsplit('.', 1)[1].lower()
    
    if file_type == 'image':
        return ext in ALLOWED_IMAGE_EXTENSIONS
    elif file_type == 'video':
        return ext in ALLOWED_VIDEO_EXTENSIONS
    
    return False

@app.route('/')
@app.route('/feed')
def feed():
    """Display main feed with all posts and recent comments"""
    # Get all posts ordered by creation date (newest first)
    posts = Post.query.order_by(Post.created_at.desc()).all()
    
    # Add comment count for each post
    posts_data = []
    for post in posts:
        comment_count = Comment.query.filter_by(post_id=post.id).count()
        posts_data.append({
            'post': post,
            'comment_count': comment_count
        })
    
    # Get recent comments for sidebar/section
    recent_comments = Comment.query.join(Post)\
                                  .order_by(Comment.created_at.desc())\
                                  .limit(5).all()
    
    return render_template('feed.html', posts_data=posts_data, recent_comments=recent_comments)

@app.route('/create_post', methods=['GET', 'POST'])
@login_required
def create_post():
    """Create a new post"""
    if request.method == 'POST':
        content = request.form.get('content', '').strip()
        
        if not content:
            flash('Post content is required', 'error')
            return render_template('create_post.html')
        
        if len(content) > 2000:
            flash('Post content is too long (maximum 2000 characters)', 'error')
            return render_template('create_post.html')
        
        # Handle image upload
        image_path = None
        video_path = None
        media_type = 'text'
        
        if 'image' in request.files:
            file = request.files['image']
            if file and file.filename != '' and allowed_file(file.filename, 'image'):
                try:
                    # Generate unique filename
                    filename = secure_filename(file.filename)
                    unique_filename = f"{uuid.uuid4().hex}_{filename}"
                    file_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
                    
                    # Save file
                    file.save(file_path)
                    image_path = unique_filename
                    media_type = 'image'
                    logger.info(f"Image uploaded: {unique_filename}")
                    
                except Exception as e:
                    logger.error(f"Error uploading image: {e}")
                    flash('Error uploading image. Please try again.', 'error')
                    return render_template('create_post.html')
        
        # Handle video upload
        if 'video' in request.files:
            file = request.files['video']
            if file and file.filename != '' and allowed_file(file.filename, 'video'):
                try:
                    # Generate unique filename
                    filename = secure_filename(file.filename)
                    unique_filename = f"{uuid.uuid4().hex}_{filename}"
                    file_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
                    
                    # Save file
                    file.save(file_path)
                    video_path = unique_filename
                    media_type = 'video'
                    logger.info(f"Video uploaded: {unique_filename}")
                    
                except Exception as e:
                    logger.error(f"Error uploading video: {e}")
                    flash('Error uploading video. Please try again.', 'error')
                    return render_template('create_post.html')
        
        try:
            # Create new post
            post = Post(
                user_id=current_user.id,
                content=content,
                image_path=image_path,
                video_path=video_path,
                media_type=media_type
            )
            
            db.session.add(post)
            db.session.commit()
            
            logger.info(f"New post created by {current_user.username}: {post.id}")
            flash('Post created successfully!', 'success')
            return redirect(url_for('feed'))
            
        except Exception as e:
            logger.error(f"Error creating post: {e}")
            db.session.rollback()
            flash('Error creating post. Please try again.', 'error')
    
    return render_template('create_post.html')

@app.route('/post/<int:post_id>')
def view_post(post_id):
    """View individual post with comments"""
    post = Post.query.get_or_404(post_id)
    
    # Get only top-level comments (parent_id is None)
    # Nested replies will be loaded via the 'replies' relationship
    comments = Comment.query.filter_by(post_id=post_id, parent_id=None)\
                           .order_by(Comment.created_at.asc()).all()
    
    return render_template('post_detail.html', post=post, comments=comments)

@app.route('/delete_post/<int:post_id>', methods=['POST'])
@login_required
def delete_post(post_id):
    """Delete a post (only by the author)"""
    post = Post.query.get_or_404(post_id)
    
    if post.user_id != current_user.id:
        flash('You can only delete your own posts', 'error')
        return redirect(url_for('feed'))
    
    try:
        # Delete associated image file if exists
        if post.image_path:
            image_file_path = os.path.join(app.config['UPLOAD_FOLDER'], post.image_path)
            if os.path.exists(image_file_path):
                os.remove(image_file_path)
                logger.info(f"Deleted image file: {post.image_path}")
        
        # Delete associated video file if exists
        if post.video_path:
            video_file_path = os.path.join(app.config['UPLOAD_FOLDER'], post.video_path)
            if os.path.exists(video_file_path):
                os.remove(video_file_path)
                logger.info(f"Deleted video file: {post.video_path}")
        
        # Delete post (comments will be deleted automatically due to cascade)
        db.session.delete(post)
        db.session.commit()
        
        logger.info(f"Post deleted: {post_id} by {current_user.username}")
        flash('Post deleted successfully', 'success')
        
    except Exception as e:
        logger.error(f"Error deleting post: {e}")
        db.session.rollback()
        flash('Error deleting post. Please try again.', 'error')
    
    return redirect(url_for('profile', username=current_user.username))

@app.route('/edit_post/<int:post_id>', methods=['GET', 'POST'])
@login_required
def edit_post(post_id):
    """Edit a post (only by the author)"""
    post = Post.query.get_or_404(post_id)
    
    if post.user_id != current_user.id:
        flash('You can only edit your own posts', 'error')
        return redirect(url_for('feed'))
    
    if request.method == 'POST':
        content = request.form.get('content', '').strip()
        
        if not content:
            flash('Post content is required', 'error')
            return render_template('edit_post.html', post=post)
        
        if len(content) > 2000:
            flash('Post content is too long (maximum 2000 characters)', 'error')
            return render_template('edit_post.html', post=post)
        
        try:
            post.content = content
            db.session.commit()
            
            logger.info(f"Post edited: {post_id} by {current_user.username}")
            flash('Post updated successfully!', 'success')
            return redirect(url_for('view_post', post_id=post_id))
            
        except Exception as e:
            logger.error(f"Error editing post: {e}")
            db.session.rollback()
            flash('Error updating post. Please try again.', 'error')
    
    return render_template('edit_post.html', post=post)

@app.route('/api/posts')
def api_posts():
    """API endpoint to get posts (for AJAX loading)"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    
    posts = Post.query.order_by(Post.created_at.desc())\
                     .paginate(page=page, per_page=per_page, error_out=False)
    
    posts_data = []
    for post in posts.items:
        comment_count = Comment.query.filter_by(post_id=post.id).count()
        posts_data.append({
            'id': post.id,
            'content': post.content,
            'image_path': post.image_path,
            'author': post.author.username,
            'author_reputation': post.author.reputation_score,
            'created_at': post.created_at.isoformat(),
            'comment_count': comment_count
        })
    
    return jsonify({
        'posts': posts_data,
        'has_next': posts.has_next,
        'has_prev': posts.has_prev,
        'page': posts.page,
        'pages': posts.pages,
        'total': posts.total
    })

@app.route('/recent_comments')
def recent_comments():
    """Display recent comments across all posts with sentiment analysis"""
    # Get recent comments from all posts
    recent_comments = Comment.query.join(Post)\
                                  .order_by(Comment.created_at.desc())\
                                  .limit(20).all()
    
    return render_template('recent_comments.html', comments=recent_comments)

def init_post_routes():
    """Initialize post routes"""
    logger.info("Post routes initialized")