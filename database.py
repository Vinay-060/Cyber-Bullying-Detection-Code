from app import app, db
from models import User, Post, Comment
from werkzeug.security import generate_password_hash
import logging

logger = logging.getLogger(__name__)

def init_db():
    """Initialize database and create all tables"""
    with app.app_context():
        try:
            # Drop all tables and recreate (for development)
            db.drop_all()
            db.create_all()
            
            # Create sample users
            create_sample_data()
            
            logger.info("Database initialized successfully")
            
        except Exception as e:
            logger.error(f"Error initializing database: {e}")
            raise

def create_sample_data():
    """Create sample users and posts for testing"""
    try:
        # Create sample users
        users_data = [
            {
                'username': 'giri',
                'email': 'giri@example.com',
                'password': 'giri@2003',
                'reputation_score': 49.5
            },
            {
                'username': 'dhanu',
                'email': 'dhanu@example.com', 
                'password': 'dhanu@2003',
                'reputation_score': 48.2
            },
            {
                'username': 'kushal',
                'email': 'kushal@example.com',
                'password': 'kushi@2004',
                'reputation_score': 47.8
            }
        ]
        
        created_users = []
        for user_data in users_data:
            user = User(
                username=user_data['username'],
                email=user_data['email'],
                password_hash=generate_password_hash(user_data['password']),
                reputation_score=user_data['reputation_score']
            )
            db.session.add(user)
            created_users.append(user)
        
        db.session.commit()
        
        # Create sample posts
        posts_data = [
            {
                'user_id': 1,
                'content': 'Welcome to our Instagram clone! This is my first post here. Excited to share my journey with you all! 📸✨'
            },
            {
                'user_id': 2,
                'content': 'Beautiful sunset today! Nature never fails to amaze me. Hope everyone is having a great day! 🌅'
            },
            {
                'user_id': 3,
                'content': 'Just finished an amazing book. Reading is such a wonderful way to explore new worlds and ideas! 📚'
            },
            {
                'user_id': 1,
                'content': 'Cooking experiment today - homemade pasta! It turned out better than expected. Sharing the recipe soon! 🍝'
            }
        ]
        
        for post_data in posts_data:
            post = Post(
                user_id=post_data['user_id'],
                content=post_data['content']
            )
            db.session.add(post)
        
        db.session.commit()
        
        # Create sample comments
        comments_data = [
            {
                'user_id': 2,
                'post_id': 1,
                'content': 'Welcome! Looking forward to your posts!'
            },
            {
                'user_id': 3,
                'post_id': 1,
                'content': 'Great to have you here!'
            },
            {
                'user_id': 1,
                'post_id': 2,
                'content': 'Absolutely stunning! Thanks for sharing!'
            },
            {
                'user_id': 2,
                'post_id': 3,
                'content': 'What book was it? I love reading recommendations!'
            }
        ]
        
        for comment_data in comments_data:
            comment = Comment(
                user_id=comment_data['user_id'],
                post_id=comment_data['post_id'],
                content=comment_data['content'],
                toxicity_score=0.1,  # Low toxicity for positive comments
                sentiment='positive'
            )
            db.session.add(comment)
        
        db.session.commit()
        
        logger.info("Sample data created successfully")
        logger.info(f"Created {len(users_data)} users, {len(posts_data)} posts, {len(comments_data)} comments")
        
    except Exception as e:
        logger.error(f"Error creating sample data: {e}")
        db.session.rollback()
        raise

def reset_database():
    """Reset database - drop and recreate all tables"""
    with app.app_context():
        try:
            db.drop_all()
            db.create_all()
            logger.info("Database reset successfully")
        except Exception as e:
            logger.error(f"Error resetting database: {e}")
            raise

def get_database_stats():
    """Get database statistics"""
    with app.app_context():
        try:
            user_count = User.query.count()
            post_count = Post.query.count()
            comment_count = Comment.query.count()
            
            stats = {
                'users': user_count,
                'posts': post_count,
                'comments': comment_count
            }
            
            logger.info(f"Database stats: {stats}")
            return stats
            
        except Exception as e:
            logger.error(f"Error getting database stats: {e}")
            return None

if __name__ == "__main__":
    init_db()
    print("Database initialized with sample data")
    print("Sample users created:")
    print("- alice / password123 (reputation: 49.5)")
    print("- bob / password123 (reputation: 48.2)")
    print("- charlie / password123 (reputation: 47.8)")