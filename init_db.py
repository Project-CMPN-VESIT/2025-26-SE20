#!/usr/bin/env python
"""
Database initialization script for New Adarsh School Website
"""

from app import app, db
from models import User

def init_db():
    print("=" * 50)
    print("Initializing Database")
    print("=" * 50)
    
    with app.app_context():
        print("\n1. Creating database tables...")
        db.create_all()
        print("   ✓ Tables created successfully")
        
        print("\n2. Setting up admin user...")
        admin = User.query.filter_by(username='admin').first()
        
        if admin:
            print("   ✓ Admin user already exists")
        else:
            user = User(username='admin', email='admin@adarshschool.edu.in')
            user.set_password('admin123')
            db.session.add(user)
            db.session.commit()
            print("   ✓ Admin user created successfully!")
            print("      Username: admin")
            print("      Password: admin123")
        
        print("\n" + "=" * 50)
        print("✓ Database setup complete!")
        print("=" * 50)
        print("\nYou can now start the application with: python app.py")
        print("Admin panel: http://127.0.0.1:5000/admin/login")

if __name__ == '__main__':
    init_db()
