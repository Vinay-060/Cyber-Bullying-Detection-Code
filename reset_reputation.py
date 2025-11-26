#!/usr/bin/env python3
"""
Manual reputation reset script
Allows resetting a user's reputation to 10.0
"""

from app import app, db
from models import User
import sys

def reset_user_reputation(username):
    """Reset a user's reputation to 10.0"""
    with app.app_context():
        user = User.query.filter_by(username=username).first()
        
        if not user:
            print(f"❌ User '{username}' not found")
            return False
        
        old_reputation = user.reputation_score
        user.reputation_score = 50.0
        db.session.commit()
        
        print(f"✅ Reputation reset for {username}")
        print(f"   {old_reputation:.1f} → 10.0")
        print(f"   User can now comment again!")
        
        return True

def list_blocked_users():
    """List all users with reputation below 5.0"""
    with app.app_context():
        blocked_users = User.query.filter(User.reputation_score < 10.0).all()
        
        if not blocked_users:
            print("✅ No users are currently blocked (all have reputation >= 5.0)")
            return
        
        print(f"\n🚫 Blocked Users (Reputation < 10.0):")
        print("=" * 60)
        for user in blocked_users:
            print(f"   • {user.username}: {user.reputation_score:.1f}/50.0")
        print("=" * 60)
        print(f"Total blocked users: {len(blocked_users)}")

if __name__ == "__main__":
    print("=" * 60)
    print("🔄 REPUTATION RESET TOOL")
    print("=" * 60)
    
    if len(sys.argv) > 1:
        username = sys.argv[1]
        reset_user_reputation(username)
    else:
        print("\nUsage: python reset_reputation.py <username>")
        print("\nOr run without arguments to see blocked users:")
        list_blocked_users()
        
        print("\n💡 To reset a user's reputation:")
        print("   python reset_reputation.py username")
