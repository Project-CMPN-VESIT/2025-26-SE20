# New Adarsh English Medium School Website

A complete school website with a fully functional admin panel for managing school information, activities, events, staff, committee members, and more.

## Features

✅ **Public Website Pages**
- Home page with featured activities and events
- About Us page
- Mission & Vision pages
- Principal's Message page with photo
- School Activities section with image galleries
- Events section with expandable image galleries
- Staff directory (categorized by role)
- Working Committee members display
- Contact page with contact form

✅ **Admin Panel Features**
- Secure login system with username/password
- Dashboard with statistics
- School information editor (logo, tagline, mission, vision, principal details)
- Activity management (add/edit/delete with image uploads)
- Event management (add/edit/delete with multi-image upload)
- Staff management (categorized by role with photo uploads)
- Committee member management with photo uploads
- Page banner/background image management
- Contact message viewer
- All changes saved permanently to SQLite database

✅ **Design & UX**
- Modern, responsive Bootstrap 5 design
- Professional color scheme with gradients
- Card-based layout with hover effects
- Smooth animations and transitions
- Mobile-optimized (works on all devices)
- Admin panel with sidebar navigation
- Modal-based editing for streamlined workflow

## Installation & Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Initialize Database

First, start Python and create the admin user:

```bash
python
>>> from app import app, db
>>> from models import User
>>> with app.app_context():
...     db.create_all()
...     user = User(username='admin')
...     user.set_password('admin123')
...     db.session.add(user)
...     db.session.commit()
>>> exit()
```

Or use the Flask CLI:

```bash
flask shell
>>> db.create_all()
>>> user = User(username='admin')
>>> user.set_password('admin123')
>>> db.session.add(user)
>>> db.session.commit()
>>> exit()
```

### 3. Run the Application

```bash
python app.py
```

The website will be available at: **http://127.0.0.1:5000**

### 4. Admin Login

Navigate to: **http://127.0.0.1:5000/admin/login**

Default credentials:
- **Username**: admin
- **Password**: admin123

## Project Structure

```
Adarsh school/
├── app.py                 # Main Flask application
├── config.py              # Configuration settings
├── models.py              # Database models
├── requirements.txt       # Python dependencies
├── .env                   # Environment variables
│
├── static/
│   ├── css/
│   │   └── style.css      # Main stylesheet
│   ├── js/
│   │   └── main.js        # JavaScript utilities
│   └── uploads/           # User uploaded files
│       ├── activities/
│       ├── backgrounds/
│       ├── committee/
│       ├── events/
│       ├── logos/
│       └── staff/
│
└── templates/
    ├── base.html          # Base template
    ├── index.html         # Home page
    ├── about.html         # About page
    ├── mission.html       # Mission page
    ├── vision.html        # Vision page
    ├── principal_message.html
    ├── activities.html    # Activities page
    ├── events.html        # Events page
    ├── staff.html         # Staff page
    ├── committee.html     # Committee page
    ├── contact.html       # Contact page
    ├── admin/
    │   ├── login.html     # Admin login
    │   ├── base.html      # Admin base template
    │   ├── dashboard.html
    │   ├── edit_school_info.html
    │   ├── manage_activities.html
    │   ├── manage_events.html
    │   ├── manage_staff.html
    │   ├── manage_committee.html
    │   ├── manage_banners.html
    │   └── messages.html
    └── errors/
        ├── 404.html
        └── 500.html
```

## Database Schema

### Users (Authentication)
- id, username, password_hash, email, created_at

### School Information
- school_name, tagline, logo, mission, vision, principal details, contact info, etc.

### Activities
- title, description, date, images (stored as JSON)

### Events
- title, description, date, time, location, images (stored as JSON)

### Staff
- name, position, qualification, experience, email, phone, bio, photo, category

### Committee Members
- name, position, description, photo, contact info

### Page Banners
- page_name, background_image, overlay_title

### Contact Messages
- name, email, phone, message, created_at, read status

## How to Use Admin Panel

### 1. Edit School Information
- Go to Admin > School Info
- Update school name, tagline, mission, vision
- Upload logo and principal photo
- Save changes

### 2. Add Activities
- Go to Admin > Activities
- Click "Add Activity"
- Fill in title, description, date
- Upload multiple images
- Save

### 3. Add Events
- Go to Admin > Events
- Click "Add Event"
- Fill in event details
- Upload gallery images
- Save

### 4. Manage Staff
- Go to Admin > Staff
- Add/Edit staff by category (Principal, Teaching, Non-Teaching)
- Upload photos
- Save qualifications and experience

### 5. Manage Committee
- Go to Admin > Committee
- Add committee members
- Assign positions (Chairman, Vice-Chairman, Secretary, Member)
- Upload photos

### 6. Customize Page Banners
- Go to Admin > Banners
- Select each page
- Upload background image
- Add overlay title
- Save

### 7. View Contact Messages
- Go to Admin > Messages
- View and manage contact form submissions
- Mark messages as read

## Important Notes

⚠️ **Security**
- Change the SECRET_KEY in config.py for production
- Use strong passwords
- Change default admin credentials after first login
- Enable HTTPS in production
- Set SESSION_COOKIE_SECURE=True in production

⚠️ **Database**
- Database is stored in school.db (SQLite)
- All changes are automatically saved
- Keep backups of your database

⚠️ **File Uploads**
- Images are stored in static/uploads/
- Maximum file size: 50MB
- Accepted formats: PNG, JPG, JPEG, GIF, WEBP

## Troubleshooting

### Login shows "wrong username or password"
- Check username and password spelling
- Ensure the admin user was created correctly
- If forgotten, delete school.db and recreate the admin user

### Images not displaying
- Check file permissions in uploads folder
- Ensure images are in correct subfolder (activities, events, etc.)
- Try clearing browser cache

### Database errors
- Delete school.db and run initialization again
- Check database file permissions
- Ensure no other process is accessing the database

### Port already in use
- Change port in app.py: `app.run(port=5001)`
- Or kill process using port 5000

## License

This project is for New Adarsh English Medium School, Jalgaon.

## Support

For issues or questions, please contact the school administrator.
