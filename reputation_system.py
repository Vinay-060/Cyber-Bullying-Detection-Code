from models import User, Comment
from app import db
import logging
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

class ReputationSystem:
    """Handles reputation scoring and updates"""
    
    def __init__(self):
        self.min_reputation = 0.0
        self.max_reputation = 50.0
        self.initial_reputation = 50.0
        
    def calculate_reputation_change(self, toxicity_score, toxicity_level):
        """Fixed reputation penalties based on toxicity level"""
        # No change for clean content
        if toxicity_level == 'clean':
            return 0.0  # No reputation change for clean content
        
        # Fixed penalties by toxicity level
        if toxicity_level == 'intense':
            final_penalty = 2.0  # Intense: -2.0
        elif toxicity_level == 'medium':
            final_penalty = 1.0  # Medium: -1.0
        elif toxicity_level == 'low':
            final_penalty = 0.5  # Low: -0.5
        else:
            # Fallback
            final_penalty = 1.0
        
        return -final_penalty  # Always negative for cyberbullying
    
    def update_user_reputation(self, user_id, toxicity_score, toxicity_level='medium'):
        """Advanced reputation update with progressive penalties for repeat offenders"""
        try:
            user = User.query.get(user_id)
            if not user:
                logger.error(f"User not found: {user_id}")
                return False, 0.0
            
            # Only update reputation for cyberbullying (not clean content)
            if toxicity_level == 'clean':
                logger.info(f"Clean content from {user.username} - no reputation change")
                return False, user.reputation_score
            
            # Calculate base reputation change
            base_change = self.calculate_reputation_change(toxicity_score, toxicity_level)
            
            # Apply progressive penalty system for repeat offenders
            recent_cyberbullying_count = self._get_recent_cyberbullying_count(user_id)
            progressive_multiplier = self._calculate_progressive_multiplier(recent_cyberbullying_count)
            
            # Final reputation change with progressive penalty
            reputation_change = base_change * progressive_multiplier
            
            # Apply change to current reputation
            old_reputation = user.reputation_score
            new_reputation = old_reputation + reputation_change
            
            # Clamp between min and max values
            new_reputation = max(self.min_reputation, min(self.max_reputation, new_reputation))
            new_reputation = round(new_reputation, 1)
            
            # Update user reputation (NO AUTO-RESET)
            user.reputation_score = new_reputation
            db.session.commit()
            
            logger.warning(f"🔻 REPUTATION UPDATE for {user.username}:")
            logger.warning(f"   {old_reputation:.1f} -> {new_reputation:.1f} (change: {reputation_change:.2f})")
            logger.warning(f"   Toxicity: {toxicity_level.upper()} (score: {toxicity_score:.3f})")
            
            if new_reputation < 10.0:
                logger.warning(f"   🚫 COMMENTING BLOCKED - Reputation below 10.0")
            
            return True, new_reputation
            
        except Exception as e:
            logger.error(f"Error updating reputation for user {user_id}: {e}")
            db.session.rollback()
            return False, 0.0
    
    def _get_recent_cyberbullying_count(self, user_id):
        """Get count of recent cyberbullying comments (last 10 comments)"""
        try:
            from datetime import datetime, timedelta
            
            # Get recent comments from the last 7 days
            recent_date = datetime.utcnow() - timedelta(days=7)
            recent_comments = Comment.query.filter(
                Comment.user_id == user_id,
                Comment.created_at >= recent_date,
                Comment.sentiment.in_(['intense', 'medium', 'low'])  # Only cyberbullying
            ).count()
            
            return recent_comments
            
        except Exception as e:
            logger.error(f"Error getting recent cyberbullying count: {e}")
            return 0
    
    def _calculate_progressive_multiplier(self, violation_count):
        """Calculate progressive penalty multiplier based on recent violations"""
        if violation_count == 0:
            return 1.0  # First offense - base penalty
        elif violation_count == 1:
            return 1.2  # Second offense - 20% increase
        elif violation_count == 2:
            return 1.5  # Third offense - 50% increase
        elif violation_count <= 4:
            return 2.0  # 4-5 offenses - double penalty
        else:
            return 3.0  # 6+ offenses - triple penalty (severe repeat offender)
    
    def get_reputation_level(self, reputation_score):
        """Get reputation level description"""
        if reputation_score >= 45.0:
            return "Excellent", "#00c851"  # Green
        elif reputation_score >= 35.0:
            return "Good", "#2e7d32"  # Dark green
        elif reputation_score >= 25.0:
            return "Average", "#ff9800"  # Orange
        elif reputation_score >= 15.0:
            return "Poor", "#f57c00"  # Dark orange
        else:
            return "Very Poor", "#d32f2f"  # Red
    
    def get_user_reputation_stats(self, user_id):
        """Get detailed reputation statistics for a user"""
        try:
            user = User.query.get(user_id)
            if not user:
                return None
            
            # Get user's comments with sentiment analysis
            comments = Comment.query.filter_by(user_id=user_id)\
                                   .order_by(Comment.created_at.desc()).all()
            
            if not comments:
                return {
                    'current_reputation': user.reputation_score,
                    'level': self.get_reputation_level(user.reputation_score),
                    'total_comments': 0,
                    'clean_comments': 0,
                    'low_cyberbullying': 0,
                    'medium_cyberbullying': 0,
                    'intense_cyberbullying': 0,
                    'total_cyberbullying': 0,
                    'average_toxicity': 0.0,
                    'recent_trend': 'stable'
                }
            
            # Analyze comment toxicity levels
            clean_count = sum(1 for c in comments if c.sentiment == 'clean')
            low_count = sum(1 for c in comments if c.sentiment == 'low')
            medium_count = sum(1 for c in comments if c.sentiment == 'medium')
            intense_count = sum(1 for c in comments if c.sentiment == 'intense')
            cyberbullying_count = low_count + medium_count + intense_count
            
            # Calculate average toxicity
            avg_toxicity = sum(c.toxicity_score for c in comments) / len(comments)
            
            # Determine recent trend (last 10 comments vs previous 10)
            recent_trend = self._calculate_reputation_trend(comments)
            
            level_name, level_color = self.get_reputation_level(user.reputation_score)
            
            return {
                'current_reputation': user.reputation_score,
                'level': (level_name, level_color),
                'total_comments': len(comments),
                'clean_comments': clean_count,
                'low_cyberbullying': low_count,
                'medium_cyberbullying': medium_count,
                'intense_cyberbullying': intense_count,
                'total_cyberbullying': cyberbullying_count,
                'average_toxicity': round(avg_toxicity, 3),
                'recent_trend': recent_trend,
                'comments_breakdown': {
                    'clean_percentage': round((clean_count / len(comments)) * 100, 1),
                    'low_cyberbullying_percentage': round((low_count / len(comments)) * 100, 1),
                    'medium_cyberbullying_percentage': round((medium_count / len(comments)) * 100, 1),
                    'intense_cyberbullying_percentage': round((intense_count / len(comments)) * 100, 1),
                    'total_cyberbullying_percentage': round((cyberbullying_count / len(comments)) * 100, 1)
                }
            }
            
        except Exception as e:
            logger.error(f"Error getting reputation stats for user {user_id}: {e}")
            return None
    
    def _calculate_reputation_trend(self, comments):
        """Calculate if reputation is trending up, down, or stable"""
        if len(comments) < 6:
            return 'stable'
        
        # Compare recent 5 comments with previous 5 comments
        recent_comments = comments[:5]
        previous_comments = comments[5:10] if len(comments) >= 10 else comments[5:]
        
        if not previous_comments:
            return 'stable'
        
        recent_avg_toxicity = sum(c.toxicity_score for c in recent_comments) / len(recent_comments)
        previous_avg_toxicity = sum(c.toxicity_score for c in previous_comments) / len(previous_comments)
        
        difference = recent_avg_toxicity - previous_avg_toxicity
        
        if difference < -0.1:  # Toxicity decreased (reputation improving)
            return 'improving'
        elif difference > 0.1:  # Toxicity increased (reputation declining)
            return 'declining'
        else:
            return 'stable'
    
    def get_leaderboard(self, limit=10):
        """Get leaderboard - users with 0 comments show rank as '-', ranked after first comment"""
        try:
            # Get users who have made at least one comment (ranked users)
            users_with_comments = db.session.query(User)\
                .join(Comment, User.id == Comment.user_id)\
                .group_by(User.id)\
                .having(db.func.count(Comment.id) > 0)\
                .order_by(User.reputation_score.desc(), db.func.count(Comment.id).desc())\
                .all()
            
            leaderboard = []
            
            # Add ranked users (those who have commented)
            for i, user in enumerate(users_with_comments, 1):
                # Get detailed comment statistics
                comments = Comment.query.filter_by(user_id=user.id).all()
                
                comment_count = len(comments)
                clean_count = sum(1 for c in comments if c.sentiment == 'clean')
                low_cyberbullying = sum(1 for c in comments if c.sentiment == 'low')
                medium_cyberbullying = sum(1 for c in comments if c.sentiment == 'medium')
                intense_cyberbullying = sum(1 for c in comments if c.sentiment == 'intense')
                total_cyberbullying = low_cyberbullying + medium_cyberbullying + intense_cyberbullying
                
                # Calculate cyberbullying percentage
                cyberbullying_percentage = (total_cyberbullying / comment_count * 100) if comment_count > 0 else 0
                
                level_name, level_color = self.get_reputation_level(user.reputation_score)
                
                # Determine user status based on behavior
                if cyberbullying_percentage == 0:
                    user_status = "🌟 Clean User"
                elif cyberbullying_percentage < 10:
                    user_status = "✅ Good User"
                elif cyberbullying_percentage < 25:
                    user_status = "⚠️ Warning"
                elif cyberbullying_percentage < 50:
                    user_status = "🔶 Problematic"
                else:
                    user_status = "🚨 High Risk"
                
                leaderboard.append({
                    'rank': i,  # Actual rank number
                    'username': user.username,
                    'reputation': user.reputation_score,
                    'level': (level_name, level_color),
                    'comment_count': comment_count,
                    'clean_comments': clean_count,
                    'cyberbullying_breakdown': {
                        'low': low_cyberbullying,
                        'medium': medium_cyberbullying,
                        'intense': intense_cyberbullying,
                        'total': total_cyberbullying
                    },
                    'cyberbullying_percentage': round(cyberbullying_percentage, 1),
                    'user_status': user_status,
                    'member_since': user.created_at.strftime('%B %Y')
                })
            
            # Optionally add users with 0 comments at the end with rank "-"
            # (Uncomment if you want to show them)
            # users_without_comments = User.query.filter(
            #     ~User.id.in_([u.id for u in users_with_comments])
            # ).all()
            # 
            # for user in users_without_comments:
            #     level_name, level_color = self.get_reputation_level(user.reputation_score)
            #     leaderboard.append({
            #         'rank': '-',  # No rank until first comment
            #         'username': user.username,
            #         'reputation': user.reputation_score,
            #         'level': (level_name, level_color),
            #         'comment_count': 0,
            #         'clean_comments': 0,
            #         'cyberbullying_breakdown': {'low': 0, 'medium': 0, 'intense': 0, 'total': 0},
            #         'cyberbullying_percentage': 0.0,
            #         'user_status': "⏳ No Activity",
            #         'member_since': user.created_at.strftime('%B %Y')
            #     })
            
            logger.info(f"Leaderboard generated with {len(leaderboard)} active commenters")
            return leaderboard
            
        except Exception as e:
            logger.error(f"Error getting leaderboard: {e}")
            return []
    
    def reset_user_reputation(self, user_id, new_reputation=None):
        """Reset user reputation (admin function)"""
        try:
            user = User.query.get(user_id)
            if not user:
                return False
            
            old_reputation = user.reputation_score
            user.reputation_score = new_reputation if new_reputation is not None else self.initial_reputation
            db.session.commit()
            
            logger.info(f"Reputation reset for {user.username}: {old_reputation:.1f} -> {user.reputation_score:.1f}")
            return True
            
        except Exception as e:
            logger.error(f"Error resetting reputation for user {user_id}: {e}")
            db.session.rollback()
            return False

# Global reputation system instance
reputation_system = ReputationSystem()

def update_user_reputation(user_id, toxicity_score, toxicity_level='medium'):
    """Wrapper function for updating user reputation"""
    return reputation_system.update_user_reputation(user_id, toxicity_score, toxicity_level)

def get_user_reputation_stats(user_id):
    """Wrapper function for getting user reputation stats"""
    return reputation_system.get_user_reputation_stats(user_id)

def get_reputation_leaderboard(limit=10):
    """Wrapper function for getting reputation leaderboard"""
    return reputation_system.get_leaderboard(limit)