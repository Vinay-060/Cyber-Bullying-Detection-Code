"""
Script to fix any corrupted reputation score values
"""
from app import app, db
from models import User
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def fix_reputation_values():
    """Fix any corrupted reputation scores"""
    with app.app_context():
        try:
            users = User.query.all()
            
            logger.info(f"Checking {len(users)} users for corrupted reputation scores")
            
            fixed_count = 0
            for user in users:
                old_reputation = user.reputation_score
                
                # Convert to float and ensure it's a valid number
                try:
                    # Clean up the value
                    reputation_float = float(old_reputation)
                    
                    # Ensure it's within bounds
                    if reputation_float > 50.0:
                        reputation_float = 50.0
                    elif reputation_float < 0.0:
                        reputation_float = 0.0
                    
                    # Round to 1 decimal place
                    new_reputation = round(reputation_float, 1)
                    
                    if old_reputation != new_reputation:
                        user.reputation_score = new_reputation
                        fixed_count += 1
                        logger.info(f"Fixed {user.username}: {old_reputation} -> {new_reputation}")
                    
                except (ValueError, TypeError) as e:
                    # If there's an error, set to default 50.0
                    logger.warning(f"Corrupted value for {user.username}: {old_reputation} - Setting to 50.0")
                    user.reputation_score = 50.0
                    fixed_count += 1
            
            if fixed_count > 0:
                db.session.commit()
                logger.info(f"✅ Fixed {fixed_count} corrupted reputation scores")
            else:
                logger.info(f"✅ All reputation scores are valid")
            
        except Exception as e:
            logger.error(f"❌ Error fixing reputation values: {e}")
            db.session.rollback()
            raise

if __name__ == '__main__':
    print("=" * 60)
    print("FIX REPUTATION VALUES")
    print("=" * 60)
    print("This will fix any corrupted reputation score values")
    print()
    
    fix_reputation_values()
    print("\n✅ Done!")
