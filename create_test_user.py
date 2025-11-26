"""
Create a test user to verify 50.0 default reputation
"""
from app import app, db
from models import User
from werkzeug.security import generate_password_hash

with app.app_context():
    # Check if test user exists
    test_user = User.query.filter_by(username='TestUser50').first()
    
    if test_user:
        print(f"User 'TestUser50' already exists")
        print(f"Reputation: {test_user.reputation_score}/50.0")
    else:
        # Create new test user
        new_user = User(
            username='TestUser50',
            email='testuser50@example.com',
            password_hash=generate_password_hash('password123')
        )
        
        db.session.add(new_user)
        db.session.commit()
        
        print(f"✅ Created new user: {new_user.username}")
        print(f"✅ Default reputation: {new_user.reputation_score}/50.0")
        print(f"\nLogin credentials:")
        print(f"  Username: TestUser50")
        print(f"  Password: password123")
    
    print("\n" + "="*50)
    print("All users:")
    print("="*50)
    users = User.query.all()
    for user in users:
        print(f"{user.username}: {user.reputation_score}/50.0")
