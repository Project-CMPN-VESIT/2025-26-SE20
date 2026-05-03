#!/bin/bash

echo "===================================="
echo "New Adarsh School Website Setup"
echo "===================================="
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null
then
    echo "Python 3 is not installed. Please install Python 3.8 or higher."
    echo "Visit: https://www.python.org/downloads/"
    exit 1
fi

echo "Python found!"
echo ""

# Install dependencies
echo "Installing dependencies..."
pip3 install -r requirements.txt --quiet

if [ $? -ne 0 ]; then
    echo "Failed to install dependencies."
    exit 1
fi

echo "Dependencies installed successfully!"
echo ""

# Initialize database and create admin user
echo "Initializing database and creating admin user..."
python3 << 'EOF'
from app import app, db
from models import User

with app.app_context():
    db.create_all()
    
    # Check if admin user exists
    if not User.query.filter_by(username='admin').first():
        user = User(username='admin', email='admin@adarshschool.edu.in')
        user.set_password('admin123')
        db.session.add(user)
        db.session.commit()
        print('✓ Admin user created successfully!')
        print('  Username: admin')
        print('  Password: admin123')
    else:
        print('✓ Admin user already exists.')

print('✓ Database initialized!')
EOF

echo ""
echo "===================================="
echo "Setup Complete!"
echo "===================================="
echo ""
echo "Starting the application..."
echo ""
echo "Access the website at: http://127.0.0.1:5000"
echo "Admin panel at: http://127.0.0.1:5000/admin/login"
echo ""
echo "Default Admin Credentials:"
echo "  Username: admin"
echo "  Password: admin123"
echo ""

python3 app.py
