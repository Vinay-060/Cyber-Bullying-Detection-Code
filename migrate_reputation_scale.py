"""
Migration script to update reputation scale from 10.0 to 50.0
Run this once to update existing users
"""
from app import app, db
from models import User
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def migrate_reputation_scale():
    """Update all users' reputation scores from 10.0 scale to 50.0 scale"""
    with app.app_context():
        try:
            # Get all users
            users = User.query.all()
            
            logger.info(f"Found {len(users)} users to migrate")
            
            updated_count = 0
            for user in users:
                old_reputation = user.reputation_score
                
                # Scale from 0-10 to 0-50 (multiply by 5)
                new_reputation = old_reputation * 5.0
                
                # Ensure it's within bounds
                new_reputation = max(0.0, min(50.0, new_reputation))
                new_reputation = round(new_reputation, 1)
                
                user.reputation_score = new_reputation
                updated_count += 1
                
                logger.info(f"Updated {user.username}: {old_reputation:.1f} -> {new_reputation:.1f}")
            
            # Commit all changes
            db.session.commit()
            
            logger.info(f"✅ Successfully migrated {updated_count} users to new reputation scale (0-50)")
            logger.info(f"   Default reputation is now 50.0")
            logger.info(f"   Minimum reputation to comment is now 10.0")
            
        except Exception as e:
            logger.error(f"❌ Error during migration: {e}")
            db.session.rollback()
            raise

if __name__ == '__main__':
    print("=" * 60)
    print("REPUTATION SCALE MIGRATION")
    print("=" * 60)
    print("This will update all users' reputation scores from 0-10 scale to 0-50 scale")
    print("Old scores will be multiplied by 5")
    print()
    
    response = input("Do you want to proceed? (yes/no): ")
    
    if response.lower() in ['yes', 'y']:
        migrate_reputation_scale()
        print("\n✅ Migration completed successfully!")
    else:
        print("\n❌ Migration cancelled")
