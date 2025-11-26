from flask import request, jsonify, flash, redirect, url_for
from flask_login import login_required, current_user
from models import User, Post, Comment
from app import app, db
try:
    from optimized_model import OptimizedSentimentAnalyzer as SentimentAnalyzer
except ImportError:
    try:
        from fast_model import FastSentimentAnalyzer as SentimentAnalyzer
    except ImportError:
        from lstm_model import LSTMSentimentAnalyzer as SentimentAnalyzer

# Import the enhanced sentiment analyzer for exact bullying detection
from enhanced_sentiment_analyzer import EnhancedSentimentAnalyzer

from reputation_system import update_user_reputation
import logging

logger = logging.getLogger(__name__)

# Initialize analyzers
lstm_analyzer = None
enhanced_analyzer = None

def init_analyzers():
    """Initialize both LSTM and enhanced sentiment analyzers"""
    global lstm_analyzer, enhanced_analyzer
    
    # Initialize enhanced analyzer (primary for exact bullying detection)
    try:
        enhanced_analyzer = EnhancedSentimentAnalyzer()
        logger.info("Enhanced sentiment analyzer initialized successfully")
    except Exception as e:
        logger.error(f"Error initializing enhanced analyzer: {e}")
    
    # Initialize LSTM analyzer (backup)
    try:
        lstm_analyzer = SentimentAnalyzer()
        # Try to load optimized model first, then fallback to others
        if lstm_analyzer.load_model('optimized_model.h5', 'optimized_tokenizer.pkl'):
            logger.info("Optimized sentiment model loaded successfully")
            return True
        elif lstm_analyzer.load_model('fast_model.h5', 'fast_tokenizer.pkl'):
            logger.info("Fast sentiment model loaded successfully")
            return True
        elif lstm_analyzer.load_model('lstm_model.h5', 'tokenizer.pkl'):
            logger.info("LSTM model loaded successfully")
            return True
        else:
            logger.warning("No trained model found, will use enhanced analyzer only")
            return False
    except Exception as e:
        logger.error(f"Error initializing LSTM analyzer: {e}")
        return False

def analyze_comment_sentiment(text):
    """Analyze comment for cyberbullying using Gen Z dataset and keyword detection"""
    global lstm_analyzer, enhanced_analyzer
    
    # Initialize analyzers if not done
    if enhanced_analyzer is None:
        init_analyzers()
    
    try:
        # PRIMARY: Use enhanced analyzer with dataset-based classification
        if enhanced_analyzer:
            result = enhanced_analyzer.analyze_sentiment(text)
            
            # Log detailed analysis for monitoring
            if result.is_cyberbullying:
                logger.warning(f"🚨 CYBERBULLYING DETECTED - Text: '{text[:50]}...'")
                logger.warning(f"   Classification: {result.toxicity_level.upper()}")
                logger.warning(f"   Toxicity Score: {result.toxicity_score:.3f}")
                logger.warning(f"   Detection Method: {result.detection_method}")
                if result.patterns_detected:
                    logger.warning(f"   Patterns: {result.patterns_detected}")
            else:
                logger.info(f"✅ CLEAN CONTENT - Text: '{text[:50]}...'")
                logger.info(f"   No cyberbullying detected")
            
            # Return toxicity score and level for reputation calculation
            return result.toxicity_score, result.toxicity_level, result.is_cyberbullying
        
        # FALLBACK: Use LSTM model if enhanced analyzer fails
        elif lstm_analyzer and lstm_analyzer.model:
            toxicity_score, ai_sentiment = lstm_analyzer.predict_sentiment(text)
            
            # Convert AI model output to cyberbullying classification
            if toxicity_score > 0.7:
                toxicity_level = 'medium'
                is_cyberbullying = True
            elif toxicity_score > 0.5:
                toxicity_level = 'low'
                is_cyberbullying = True
            else:
                toxicity_level = 'clean'
                is_cyberbullying = False
                toxicity_score = 0.0
            
            logger.info(f"LSTM fallback analysis - Text: '{text[:50]}...' Score: {toxicity_score:.3f} Level: {toxicity_level}")
            return toxicity_score, toxicity_level, is_cyberbullying
        
        else:
            # LAST RESORT: Use basic fallback analysis
            return fallback_sentiment_analysis(text)
            
    except Exception as e:
        logger.error(f"Error in cyberbullying analysis: {e}")
        return fallback_sentiment_analysis(text)

def fallback_sentiment_analysis(text):
    """Fallback cyberbullying detection with basic pattern matching"""
    text_lower = text.lower()
    
    # INTENSE CYBERBULLYING KEYWORDS - Including sexual harassment and extreme profanity
    intense_keywords = [
        'kill yourself', 'kms', 'unalive', 'fuck you to the core', 'die', 'death', 'murder',
        'violence', 'you need therapy', 'mentally ill core', 'depression core',
        'motherfucker', 'have sex with me', 'fuck you bitch', 'prostitute', 'nude', 'cum',
        'blowjob', 'jucy pussy', 'bsdk', 'rndk'
    ]
    
    # MEDIUM CYBERBULLYING KEYWORDS
    medium_keywords = [
        'hate', 'stupid', 'idiot', 'worthless', 'garbage', 'disgusting', 'pathetic', 'loser',
        'fuck', 'bitch', 'asshole', 'moron', 'retard', 'ugly af', 'built like a fridge',
        'you fell off', 'cringe', 'npc', 'seek help lol', 'attention seeker'
    ]
    
    # LOW CYBERBULLYING KEYWORDS
    low_keywords = [
        'mid', 'busted', 'flop', 'basic', 'crusty', 'dusty', 'zero riz', 'ratioed', 'clown',
        'irrelevant', 'delulu', 'try-hard', 'crybaby', 'emo', 'go touch grass', 'cope harder',
        'karen', 'simp', 'triggered', 'snowflake', 'beta', 'stay mad', 'shit', 'worse'
    ]
    
    import re
    
    # Check for cyberbullying patterns
    intense_matches = []
    medium_matches = []
    low_matches = []
    
    # Check intense patterns
    for keyword in intense_keywords:
        if ' ' in keyword:
            if keyword in text_lower:
                intense_matches.append(keyword)
        else:
            if re.search(r'\b' + re.escape(keyword) + r'\b', text_lower):
                intense_matches.append(keyword)
    
    # Check medium patterns
    for keyword in medium_keywords:
        if ' ' in keyword:
            if keyword in text_lower:
                medium_matches.append(keyword)
        else:
            if re.search(r'\b' + re.escape(keyword) + r'\b', text_lower):
                medium_matches.append(keyword)
    
    # Check low patterns
    for keyword in low_keywords:
        if ' ' in keyword:
            if keyword in text_lower:
                low_matches.append(keyword)
        else:
            if re.search(r'\b' + re.escape(keyword) + r'\b', text_lower):
                low_matches.append(keyword)
    
    # Determine cyberbullying level and score
    if len(intense_matches) > 0:
        toxicity_score = 0.95
        toxicity_level = 'intense'
        is_cyberbullying = True
        logger.warning(f"🚨 INTENSE CYBERBULLYING - Keywords: {intense_matches}")
    elif len(medium_matches) > 0:
        toxicity_score = 0.7
        toxicity_level = 'medium'
        is_cyberbullying = True
        logger.warning(f"🔶 MEDIUM CYBERBULLYING - Keywords: {medium_matches}")
    elif len(low_matches) > 0:
        toxicity_score = 0.4
        toxicity_level = 'low'
        is_cyberbullying = True
        logger.info(f"🔸 LOW CYBERBULLYING - Keywords: {low_matches}")
    else:
        # Clean content - no cyberbullying detected
        toxicity_score = 0.0
        toxicity_level = 'clean'
        is_cyberbullying = False
        logger.info(f"✅ CLEAN CONTENT - No cyberbullying detected")
    
    logger.info(f"Fallback analysis - Text: '{text[:50]}...' Score: {toxicity_score:.3f} Level: {toxicity_level}")
    return toxicity_score, toxicity_level, is_cyberbullying

@app.route('/add_comment', methods=['POST'])
@login_required
def add_comment():
    """Add a new comment to a post"""
    try:
        data = request.get_json()
        post_id = data.get('post_id')
        parent_id = data.get('parent_id')  # For nested comments (reply to comment)
        content = data.get('content', '').strip()
        
        if not post_id or not content:
            return jsonify({'success': False, 'error': 'Missing post ID or content'}), 400
        
        # BLOCK COMMENTING IF REPUTATION IS BELOW 10.0
        if current_user.reputation_score < 10.0:
            logger.warning(f"🚫 COMMENT BLOCKED for {current_user.username} - reputation below 10.0")
            return jsonify({
                'success': False,
                'error': 'COMMENTING BLOCKED',
                'blocked': True,
                'reputation': current_user.reputation_score,
                'message': f'Your reputation score is {current_user.reputation_score:.1f}/50.0. You need at least 10.0/50.0 to comment. Improve your behavior to unlock commenting.'
            }), 403
        
        # Validate post exists
        post = Post.query.get(post_id)
        if not post:
            return jsonify({'success': False, 'error': 'Post not found'}), 404
        
        # Validate content length
        if len(content) > 500:
            return jsonify({'success': False, 'error': 'Comment too long (max 500 characters)'}), 400
        
        # Analyze comment for cyberbullying
        toxicity_score, toxicity_level, is_cyberbullying = analyze_comment_sentiment(content)
        
        # BLOCK INTENSIVE TOXIC COMMENTS ONLY IF REPUTATION < 10.0
        if toxicity_level == 'intense' and current_user.reputation_score < 10.0:
            logger.warning(f"🚫 INTENSIVE TOXIC COMMENT BLOCKED from {current_user.username} (reputation: {current_user.reputation_score:.1f})")
            logger.warning(f"   Content: '{content[:50]}...'")
            logger.warning(f"   Toxicity Score: {toxicity_score:.3f}")
            
            return jsonify({
                'success': False,
                'error': 'INTENSIVE COMMENT BLOCKED',
                'blocked': True,
                'toxicity_level': toxicity_level,
                'toxicity_score': toxicity_score,
                'reputation': current_user.reputation_score,
                'message': f'Your reputation is {current_user.reputation_score:.1f}/50.0. Users with reputation below 10.0 cannot post intensive toxic comments. Toxicity level: {toxicity_level.upper()} (score: {toxicity_score:.2f}).'
            }), 403
        
        # Create comment with new fields (including parent_id for nested comments)
        comment = Comment(
            user_id=current_user.id,
            post_id=post_id,
            parent_id=parent_id,  # None for top-level comments, comment_id for replies
            content=content,
            toxicity_score=toxicity_score,
            sentiment=toxicity_level  # Store toxicity level in sentiment field
        )
        
        db.session.add(comment)
        db.session.commit()
        
        # Update reputation ONLY for cyberbullying (not clean content)
        reputation_updated = False
        if is_cyberbullying:
            success, new_reputation = update_user_reputation(current_user.id, toxicity_score, toxicity_level)
            reputation_updated = success
            if success:
                logger.warning(f"🔻 REPUTATION PENALTY APPLIED to {current_user.username}")
                logger.warning(f"   Toxicity Level: {toxicity_level.upper()}")
                logger.warning(f"   New Reputation: {new_reputation:.1f}/50.0")
        else:
            logger.info(f"✅ Clean comment from {current_user.username} - no reputation change")
        
        # Get updated user data
        updated_user = User.query.get(current_user.id)
        new_reputation = updated_user.reputation_score if updated_user else current_user.reputation_score
        
        logger.info(f"Comment added by {current_user.username} on post {post_id}: toxicity_level={toxicity_level}, score={toxicity_score:.3f}, cyberbullying={is_cyberbullying}")
        
        return jsonify({
            'success': True,
            'comment': {
                'id': comment.id,
                'content': comment.content,
                'author': current_user.username,
                'parent_id': parent_id,  # Include parent_id in response
                'toxicity_level': toxicity_level,
                'toxicity_score': toxicity_score,
                'is_cyberbullying': is_cyberbullying,
                'created_at': comment.created_at.isoformat()
            },
            'new_reputation': new_reputation if reputation_updated else None,
            'reputation_changed': reputation_updated
        })
        
    except Exception as e:
        logger.error(f"Error adding comment: {e}")
        db.session.rollback()
        return jsonify({'success': False, 'error': 'Internal server error'}), 500

@app.route('/delete_comment/<int:comment_id>', methods=['POST'])
@login_required
def delete_comment(comment_id):
    """Delete a comment (only by the author)"""
    comment = Comment.query.get_or_404(comment_id)
    
    if comment.user_id != current_user.id:
        flash('You can only delete your own comments', 'error')
        return redirect(url_for('feed'))
    
    try:
        post_id = comment.post_id
        db.session.delete(comment)
        db.session.commit()
        
        logger.info(f"Comment deleted: {comment_id} by {current_user.username}")
        flash('Comment deleted successfully', 'success')
        
        return redirect(url_for('view_post', post_id=post_id))
        
    except Exception as e:
        logger.error(f"Error deleting comment: {e}")
        db.session.rollback()
        flash('Error deleting comment. Please try again.', 'error')
        return redirect(url_for('feed'))

@app.route('/api/comments/<int:post_id>')
def api_comments(post_id):
    """API endpoint to get comments for a post with nested reply support"""
    try:
        # Get all comments for the post
        all_comments = Comment.query.filter_by(post_id=post_id)\
                               .order_by(Comment.created_at.asc()).all()
        
        # Organize comments into top-level and replies
        comments_data = []
        replies_map = {}  # Map of parent_id to list of replies
        
        # First pass: separate top-level comments and replies
        for comment in all_comments:
            comment_data = {
                'id': comment.id,
                'content': comment.content,
                'author': comment.author.username,
                'author_reputation': comment.author.reputation_score,
                'author_id': comment.author.id,
                'sentiment': comment.sentiment,
                'toxicity_score': comment.toxicity_score,
                'parent_id': comment.parent_id,
                'created_at': comment.created_at.isoformat(),
                'replies': []  # Will be populated in second pass
            }
            
            if comment.parent_id is None:
                # Top-level comment
                comments_data.append(comment_data)
            else:
                # Reply to another comment
                if comment.parent_id not in replies_map:
                    replies_map[comment.parent_id] = []
                replies_map[comment.parent_id].append(comment_data)
        
        # Second pass: attach replies to their parent comments
        for comment in comments_data:
            if comment['id'] in replies_map:
                comment['replies'] = replies_map[comment['id']]
        
        return jsonify({
            'success': True,
            'comments': comments_data,
            'total_comments': len(all_comments),
            'top_level_comments': len(comments_data)
        })
        
    except Exception as e:
        logger.error(f"Error fetching comments: {e}")
        return jsonify({'success': False, 'error': 'Internal server error'}), 500

@app.route('/moderate_comment/<int:comment_id>', methods=['POST'])
@login_required
def moderate_comment(comment_id):
    """Moderate a comment (admin functionality)"""
    # This could be extended for admin users to moderate comments
    comment = Comment.query.get_or_404(comment_id)
    
    # For now, only allow users to moderate their own comments
    if comment.user_id != current_user.id:
        return jsonify({'success': False, 'error': 'Unauthorized'}), 403
    
    try:
        action = request.json.get('action')
        
        if action == 'hide':
            # Mark comment as hidden (you could add a 'hidden' field to Comment model)
            pass
        elif action == 'reanalyze':
            # Re-analyze comment for cyberbullying
            toxicity_score, toxicity_level, is_cyberbullying = analyze_comment_sentiment(comment.content)
            comment.toxicity_score = toxicity_score
            comment.sentiment = toxicity_level
            db.session.commit()
            
            return jsonify({
                'success': True,
                'new_toxicity_level': toxicity_level,
                'new_toxicity_score': toxicity_score,
                'is_cyberbullying': is_cyberbullying
            })
        
        return jsonify({'success': False, 'error': 'Invalid action'})
        
    except Exception as e:
        logger.error(f"Error moderating comment: {e}")
        return jsonify({'success': False, 'error': 'Internal server error'}), 500

def init_comment_routes():
    """Initialize comment routes and sentiment analyzers"""
    init_analyzers()
    logger.info("Comment routes and enhanced sentiment analyzers initialized")