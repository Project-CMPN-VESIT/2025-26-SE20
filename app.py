import os
import json
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, session, send_from_directory
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from flask_sqlalchemy import SQLAlchemy
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash
from datetime import datetime, date
from functools import wraps
import mimetypes

from config import config
from models import (db, User, SchoolInfo, Announcement, PageBanner, Contact, 
                    Activity, GalleryImage, AcademicResource, Faculty, AdmissionProcedure, HomePageSection)

# Initialize Flask app
app = Flask(__name__, template_folder='templates', static_folder='static')
env = os.environ.get('FLASK_ENV', 'development')
app.config.from_object(config[env])

# Initialize extensions
db.init_app(app)
login_manager = LoginManager(app)
login_manager.login_view = 'admin_login'
login_manager.login_message = 'Please log in to access the admin panel.'

# Create upload folders if they don't exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
for subfolder in ['backgrounds', 'logos', 'gallery', 'staff', 'resources', 'committee', 'events', 'activities']:
    os.makedirs(os.path.join(app.config['UPLOAD_FOLDER'], subfolder), exist_ok=True)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Create admin user on startup if it doesn't exist
with app.app_context():
    try:
        db.create_all()
        admin_user = User.query.filter_by(username='admin').first()
        if not admin_user:
            admin_user = User(username='admin', email='admin@adarshschool.edu.in')
            admin_user.set_password('admin123')
            db.session.add(admin_user)
            db.session.commit()
    except:
        pass

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

def allowed_document(filename):
    """Check if document extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_DOCUMENT_EXTENSIONS']

def save_upload_file(file, subfolder):
    """Save uploaded file to designated folder"""
    if file and file.filename and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        # Add timestamp to make filename unique
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_")
        filename = timestamp + filename
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], subfolder, filename)
        file.save(filepath)
        return filename
    return None

def save_document_file(file, subfolder):
    """Save uploaded document file to designated folder"""
    if file and file.filename and allowed_document(file.filename):
        filename = secure_filename(file.filename)
        # Add timestamp to make filename unique
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_")
        filename = timestamp + filename
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], subfolder, filename)
        file.save(filepath)
        return filename
    return None

def get_school_info():
    """Get or create default school info"""
    info = SchoolInfo.query.first()
    if not info:
        info = SchoolInfo(
            school_name='New Adarsh English Medium School',
            tagline='Excellence in Education',
            address='Jalgaon, Maharashtra',
            email='info@adarshschool.edu.in',
            phone='+91-9999999999'
        )
        db.session.add(info)
        db.session.commit()
    return info

# ========================
# PUBLIC ROUTES
# ========================

@app.route('/')
def index():
    """Home page"""
    school_info = get_school_info()
    banner = PageBanner.query.filter_by(page_name='home').first()
    
    # Create default home banner if it doesn't exist
    if not banner:
        banner = PageBanner(page_name='home', overlay_title='Welcome to')
        db.session.add(banner)
        db.session.commit()
    
    announcements = Announcement.query.filter_by(is_active=True).order_by(Announcement.created_at.desc()).all()
    
    # Get home page sections
    sections = HomePageSection.query.filter_by(is_visible=True).order_by(HomePageSection.display_order).all()
    
    return render_template('index.html', school_info=school_info, banner=banner, announcements=announcements, sections=sections)

@app.route('/about')
def about():
    """About page"""
    school_info = get_school_info()
    banner = PageBanner.query.filter_by(page_name='about').first()
    return render_template('about.html', school_info=school_info, banner=banner)

@app.route('/mission')
def mission():
    """Mission page"""
    school_info = get_school_info()
    banner = PageBanner.query.filter_by(page_name='mission').first()
    return render_template('mission.html', school_info=school_info, banner=banner)

@app.route('/vision')
def vision():
    """Vision page"""
    school_info = get_school_info()
    banner = PageBanner.query.filter_by(page_name='vision').first()
    return render_template('vision.html', school_info=school_info, banner=banner)

@app.route('/principal')
def principal_message():
    """Principal's Message page"""
    school_info = get_school_info()
    banner = PageBanner.query.filter_by(page_name='principal').first()
    return render_template('principal_message.html', school_info=school_info, banner=banner)

@app.route('/announcements')
def announcements():
    """Announcements page"""
    school_info = get_school_info()
    banner = PageBanner.query.filter_by(page_name='announcements').first()
    all_announcements = Announcement.query.order_by(Announcement.created_at.desc()).all()
    return render_template('announcements.html', school_info=school_info, banner=banner, announcements=all_announcements)

@app.route('/contact', methods=['GET', 'POST'])
def contact():
    """Contact page"""
    school_info = get_school_info()
    banner = PageBanner.query.filter_by(page_name='contact').first()
    
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        phone = request.form.get('phone', '').strip()
        message = request.form.get('message', '').strip()
        
        if name and email and message:
            contact_msg = Contact(name=name, email=email, phone=phone, message=message)
            db.session.add(contact_msg)
            db.session.commit()
            flash('Thank you for your message! We will get back to you soon.', 'success')
            return redirect(url_for('contact'))
        else:
            flash('Please fill in all required fields.', 'danger')
    
    return render_template('contact.html', school_info=school_info, banner=banner)

# ========================
# ACTIVITIES ROUTES
# ========================

@app.route('/activities')
def activities():
    """Activities page"""
    school_info = get_school_info()
    banner = PageBanner.query.filter_by(page_name='activities').first()
    
    # Get unique categories
    categories = ['Celebration of Special Days', 'Competition for Pre-Primary', 
                  'Competition for Primary and High School', 'Parents Teacher Meeting', 'List of Holidays']
    
    activities_by_category = {}
    for category in categories:
        activities_by_category[category] = Activity.query.filter_by(category=category).order_by(Activity.activity_date.desc()).all()
    
    return render_template('activities.html', school_info=school_info, banner=banner, 
                         activities_by_category=activities_by_category, categories=categories)

# ========================
# GALLERY ROUTES
# ========================

@app.route('/gallery')
def gallery():
    """Gallery page"""
    school_info = get_school_info()
    banner = PageBanner.query.filter_by(page_name='gallery').first()
    images = GalleryImage.query.order_by(GalleryImage.created_at.desc()).all()
    
    return render_template('gallery.html', school_info=school_info, banner=banner, images=images)

# ========================
# ACADEMIC RESOURCES ROUTES
# ========================

@app.route('/academic-resources')
def academic_resources():
    """Academic Resources page"""
    school_info = get_school_info()
    banner = PageBanner.query.filter_by(page_name='academic_resources').first()
    
    classes = ['Std 1', 'Std 2', 'Std 3', 'Std 4', 'Std 5', 'Std 6', 'Std 7', 
               'Std 8', 'Std 9', 'Std 10']
    
    resources_by_class = {}
    for class_name in classes:
        resources_by_class[class_name] = AcademicResource.query.filter_by(class_name=class_name).order_by(AcademicResource.created_at.desc()).all()
    
    return render_template('academic_resources.html', school_info=school_info, banner=banner,
                         resources_by_class=resources_by_class, classes=classes)

@app.route('/downloads/<path:filepath>')
def download_resource(filepath):
    """Download academic resource"""
    return send_from_directory(app.config['UPLOAD_FOLDER'], filepath)

# ========================
# FACULTY ROUTES
# ========================

@app.route('/faculty')
def faculty():
    """Faculty page"""
    school_info = get_school_info()
    banner = PageBanner.query.filter_by(page_name='faculty').first()
    all_faculty = Faculty.query.order_by(Faculty.standard).all()
    
    return render_template('faculty.html', school_info=school_info, banner=banner, faculty=all_faculty)

# ========================
# ADMISSION PROCEDURE ROUTES
# ========================

@app.route('/admission')
def admission():
    """Admission page"""
    school_info = get_school_info()
    banner = PageBanner.query.filter_by(page_name='admission').first()
    
    admission_info = AdmissionProcedure.query.first()
    if not admission_info:
        admission_info = AdmissionProcedure()
    
    return render_template('admission.html', school_info=school_info, banner=banner, admission_info=admission_info)

# ========================
# AUTHENTICATION ROUTES
# ========================

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    """Admin login page"""
    if current_user.is_authenticated:
        return redirect(url_for('admin_dashboard'))
    
    school_info = get_school_info()
    
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        
        if not username or not password:
            flash('Please enter username and password.', 'danger')
            return redirect(url_for('admin_login'))
        
        user = User.query.filter_by(username=username).first()
        
        if not user:
            flash('Invalid username or password.', 'danger')
            return redirect(url_for('admin_login'))
        
        if not user.check_password(password):
            flash('Invalid username or password.', 'danger')
            return redirect(url_for('admin_login'))
        
        login_user(user, remember=request.form.get('remember'))
        return redirect(url_for('admin_dashboard'))
    
    return render_template('admin/login.html', school_info=school_info, get_school_info=get_school_info)

@app.route('/admin/logout')
@login_required
def admin_logout():
    """Admin logout"""
    logout_user()
    flash('You have been logged out.', 'success')
    return redirect(url_for('index'))

# ========================
# ADMIN ROUTES
# ========================

@app.route('/admin/dashboard')
@login_required
def admin_dashboard():
    """Admin dashboard"""
    school_info = get_school_info()
    stats = {
        'announcements': Announcement.query.count(),
        'messages': Contact.query.filter_by(read=False).count()
    }
    
    recent_messages = Contact.query.order_by(Contact.created_at.desc()).limit(5).all()
    recent_announcements = Announcement.query.order_by(Announcement.created_at.desc()).limit(5).all()
    
    return render_template('admin/dashboard.html', school_info=school_info, stats=stats, messages=recent_messages, announcements=recent_announcements)

@app.route('/admin/school-info', methods=['GET', 'POST'])
@login_required
def admin_school_info():
    """Edit school information"""
    school_info = get_school_info()
    
    if request.method == 'POST':
        school_info.school_name = request.form.get('school_name', school_info.school_name)
        school_info.tagline = request.form.get('tagline', school_info.tagline)
        school_info.principal_name = request.form.get('principal_name', school_info.principal_name)
        school_info.address = request.form.get('address', school_info.address)
        school_info.phone = request.form.get('phone', school_info.phone)
        school_info.email = request.form.get('email', school_info.email)
        school_info.website = request.form.get('website', school_info.website)
        school_info.established_year = request.form.get('established_year', school_info.established_year)
        school_info.about_text = request.form.get('about_text', school_info.about_text)
        school_info.mission = request.form.get('mission', school_info.mission)
        school_info.vision = request.form.get('vision', school_info.vision)
        school_info.principal_message = request.form.get('principal_message', school_info.principal_message)
        
        # Handle logo upload
        if 'logo' in request.files:
            logo_file = request.files['logo']
            if logo_file and allowed_file(logo_file.filename):
                filename = save_upload_file(logo_file, 'logos')
                if filename:
                    school_info.logo = filename
        
        # Handle principal photo upload
        if 'principal_photo' in request.files:
            photo_file = request.files['principal_photo']
            if photo_file and allowed_file(photo_file.filename):
                filename = save_upload_file(photo_file, 'staff')
                if filename:
                    school_info.principal_photo = filename
        
        school_info.updated_at = datetime.utcnow()
        db.session.commit()
        flash('School information updated successfully!', 'success')
        return redirect(url_for('admin_school_info'))
    
    return render_template('admin/edit_school_info.html', school_info=school_info)









@app.route('/admin/banners', methods=['GET', 'POST'])
@login_required
def admin_banners():
    """Manage page banners for all pages"""
    school_info = get_school_info()
    pages = ['home', 'about', 'mission', 'vision', 'principal', 'announcements', 'contact', 'activities', 'gallery', 'faculty', 'admission']
    
    if request.method == 'POST':
        page_name = request.form.get('page_name', '').strip()
        
        if page_name not in pages:
            flash('Invalid page name!', 'warning')
            return redirect(url_for('admin_banners'))
        
        overlay_title = request.form.get('overlay_title', '').strip()
        overlay_subtitle = request.form.get('overlay_subtitle', '').strip()
        
        banner = PageBanner.query.filter_by(page_name=page_name).first()
        if not banner:
            banner = PageBanner(page_name=page_name)
        
        banner.overlay_title = overlay_title
        banner.overlay_subtitle = overlay_subtitle
        
        # Handle image upload
        if 'background_image' in request.files:
            img_file = request.files['background_image']
            if img_file and allowed_file(img_file.filename):
                filename = save_upload_file(img_file, 'backgrounds')
                if filename:
                    banner.background_image = filename
        
        if not banner.id:
            db.session.add(banner)
        
        db.session.commit()
        flash(f'{page_name.title()} page banner updated successfully!', 'success')
        return redirect(url_for('admin_banners'))
    
    # Get all banners and create missing ones
    banners = {}
    for page in pages:
        banner = PageBanner.query.filter_by(page_name=page).first()
        if not banner:
            # Create default banner if it doesn't exist
            banner = PageBanner(page_name=page, overlay_title=f'{page.title()} Page')
            db.session.add(banner)
        banners[page] = banner
    
    db.session.commit()
    
    return render_template('admin/manage_banners.html', school_info=school_info, pages=pages, banners=banners)

@app.route('/admin/home-sections', methods=['GET', 'POST'])
@login_required
def admin_home_sections():
    """Manage home page sections"""
    school_info = get_school_info()
    
    if request.method == 'POST':
        section_name = request.form.get('section_name', '').strip()
        
        section = HomePageSection.query.filter_by(section_name=section_name).first()
        if not section:
            section = HomePageSection(section_name=section_name)
        
        section.title = request.form.get('title', '').strip()
        section.description = request.form.get('description', '').strip()
        section.icon = request.form.get('icon', '').strip()
        section.button_text = request.form.get('button_text', '').strip()
        section.button_link = request.form.get('button_link', '').strip()
        section.is_visible = request.form.get('is_visible') == 'on'
        section.display_order = request.form.get('display_order', 0)
        
        # Handle image upload if provided
        if 'image' in request.files:
            img_file = request.files['image']
            if img_file and allowed_file(img_file.filename):
                filename = save_upload_file(img_file, 'backgrounds')
                if filename:
                    section.image_filename = filename
        
        if not section.id:
            db.session.add(section)
        
        db.session.commit()
        flash(f'Section "{section_name}" updated successfully!', 'success')
        return redirect(url_for('admin_home_sections'))
    
    # Get all sections
    sections = HomePageSection.query.order_by(HomePageSection.display_order).all()
    
    # Define available sections
    available_sections = [
        {'name': 'hero', 'title': 'Hero Banner', 'description': 'Main hero section content'},
        {'name': 'about', 'title': 'About Our School', 'description': 'About school section'},
        {'name': 'stats', 'title': 'Stats Section', 'description': 'Statistics cards'},
        {'name': 'announcements', 'title': 'Latest Announcements', 'description': 'Announcements preview'},
        {'name': 'features', 'title': 'Features', 'description': 'School features/highlights'},
    ]
    
    # Create missing sections with defaults
    existing_names = {s.section_name for s in sections}
    for avail in available_sections:
        if avail['name'] not in existing_names:
            section = HomePageSection(
                section_name=avail['name'],
                title=avail['title'],
                description=avail['description'],
                is_visible=True,
                display_order=len(existing_names)
            )
            db.session.add(section)
            sections.append(section)
    
    db.session.commit()
    sections = HomePageSection.query.order_by(HomePageSection.display_order).all()
    
    return render_template('admin/manage_home_sections.html', school_info=school_info, sections=sections, available_sections=available_sections)

@app.route('/admin/announcements', methods=['GET', 'POST'])
@login_required
def admin_announcements():
    """Manage announcements"""
    school_info = get_school_info()
    if request.method == 'POST':
        action = request.form.get('action')
        announcement_id = request.form.get('announcement_id')
        
        if action == 'add':
            announcement = Announcement()
        else:
            announcement = Announcement.query.get(announcement_id)
            if not announcement:
                return jsonify({'error': 'Announcement not found'}), 404
        
        announcement.title = request.form.get('title', '').strip()
        announcement.description = request.form.get('description', '').strip()
        announcement.is_active = request.form.get('is_active') == 'on'
        
        if request.form.get('announcement_date'):
            try:
                announcement.announcement_date = datetime.strptime(request.form.get('announcement_date'), '%Y-%m-%d').date()
            except:
                announcement.announcement_date = date.today()
        
        if action == 'add':
            db.session.add(announcement)
        
        db.session.commit()
        flash('Announcement saved successfully!', 'success')
        return redirect(url_for('admin_announcements'))
    
    all_announcements = Announcement.query.order_by(Announcement.created_at.desc()).all()
    return render_template('admin/manage_announcements.html', school_info=school_info, announcements=all_announcements)

@app.route('/admin/announcement/<int:announcement_id>/delete', methods=['POST'])
@login_required
def delete_announcement(announcement_id):
    """Delete announcement"""
    announcement = Announcement.query.get(announcement_id)
    if announcement:
        db.session.delete(announcement)
        db.session.commit()
        flash('Announcement deleted successfully!', 'success')
    return redirect(url_for('admin_announcements'))

@app.route('/admin/messages')
@login_required
def admin_messages():
    """View contact messages"""
    school_info = get_school_info()
    messages = Contact.query.order_by(Contact.created_at.desc()).all()
    return render_template('admin/messages.html', school_info=school_info, messages=messages)

@app.route('/admin/message/<int:msg_id>/mark-read', methods=['POST'])
@login_required
def mark_message_read(msg_id):
    """Mark message as read"""
    message = Contact.query.get(msg_id)
    if message:
        message.read = True
        db.session.commit()
    return redirect(url_for('admin_messages'))

# ========================
# ADMIN ACTIVITIES MANAGEMENT
# ========================

@app.route('/admin/activities', methods=['GET', 'POST'])
@login_required
def admin_activities():
    """Manage activities"""
    school_info = get_school_info()
    categories = ['Celebration of Special Days', 'Competition for Pre-Primary', 
                  'Competition for Primary and High School', 'Parents Teacher Meeting', 'List of Holidays']
    
    if request.method == 'POST':
        action = request.form.get('action')
        activity_id = request.form.get('activity_id')
        
        if action == 'add':
            activity = Activity()
        else:
            activity = Activity.query.get(activity_id)
            if not activity:
                flash('Activity not found!', 'danger')
                return redirect(url_for('admin_activities'))
        
        activity.category = request.form.get('category', '').strip()
        activity.description = request.form.get('description', '').strip()
        
        try:
            activity.activity_date = datetime.strptime(request.form.get('activity_date'), '%Y-%m-%d').date()
        except:
            flash('Invalid date format!', 'danger')
            return redirect(url_for('admin_activities'))
        
        if action == 'add':
            db.session.add(activity)
        
        db.session.commit()
        flash('Activity saved successfully!', 'success')
        return redirect(url_for('admin_activities'))
    
    activities_by_category = {}
    for category in categories:
        activities_by_category[category] = Activity.query.filter_by(category=category).order_by(Activity.activity_date.desc()).all()
    
    return render_template('admin/manage_activities.html', school_info=school_info, activities_by_category=activities_by_category, categories=categories)

@app.route('/admin/activity/<int:activity_id>/delete', methods=['POST'])
@login_required
def delete_activity(activity_id):
    """Delete activity"""
    activity = Activity.query.get(activity_id)
    if activity:
        db.session.delete(activity)
        db.session.commit()
        flash('Activity deleted successfully!', 'success')
    return redirect(url_for('admin_activities'))

# ========================
# ADMIN GALLERY MANAGEMENT
# ========================

@app.route('/admin/gallery', methods=['GET', 'POST'])
@login_required
def admin_gallery():
    """Manage gallery images"""
    school_info = get_school_info()
    if request.method == 'POST':
        action = request.form.get('action')
        image_id = request.form.get('image_id')
        
        if action == 'add':
            image = GalleryImage()
        else:
            image = GalleryImage.query.get(image_id)
            if not image:
                flash('Image not found!', 'danger')
                return redirect(url_for('admin_gallery'))
        
        image.title = request.form.get('title', '').strip()
        image.description = request.form.get('description', '').strip()
        
        # Handle image upload
        if 'image_file' in request.files:
            img_file = request.files['image_file']
            if img_file and allowed_file(img_file.filename):
                filename = save_upload_file(img_file, 'gallery')
                if filename:
                    image.image_filename = filename
            else:
                flash('Invalid image format! Only PNG, JPG, GIF, WebP allowed.', 'danger')
                return redirect(url_for('admin_gallery'))
        elif action == 'add':
            flash('Please select an image file!', 'danger')
            return redirect(url_for('admin_gallery'))
        
        if action == 'add':
            db.session.add(image)
        
        db.session.commit()
        flash('Gallery image saved successfully!', 'success')
        return redirect(url_for('admin_gallery'))
    
    images = GalleryImage.query.order_by(GalleryImage.created_at.desc()).all()
    return render_template('admin/manage_gallery.html', school_info=school_info, images=images)

@app.route('/admin/gallery/<int:image_id>/delete', methods=['POST'])
@login_required
def delete_gallery_image(image_id):
    """Delete gallery image"""
    image = GalleryImage.query.get(image_id)
    if image:
        db.session.delete(image)
        db.session.commit()
        flash('Gallery image deleted successfully!', 'success')
    return redirect(url_for('admin_gallery'))

# ========================
# ADMIN ACADEMIC RESOURCES MANAGEMENT
# ========================

@app.route('/admin/resources', methods=['GET', 'POST'])
@login_required
def admin_academic_resources():
    """Manage academic resources"""
    school_info = get_school_info()
    classes = ['Std 1', 'Std 2', 'Std 3', 'Std 4', 'Std 5', 'Std 6', 'Std 7', 
               'Std 8', 'Std 9', 'Std 10']
    
    if request.method == 'POST':
        action = request.form.get('action')
        resource_id = request.form.get('resource_id')
        
        if action == 'add':
            resource = AcademicResource()
        else:
            resource = AcademicResource.query.get(resource_id)
            if not resource:
                flash('Resource not found!', 'danger')
                return redirect(url_for('admin_academic_resources'))
        
        resource.class_name = request.form.get('class_name', '').strip()
        resource.title = request.form.get('title', '').strip()
        
        # Handle file upload
        if 'file' in request.files:
            file = request.files['file']
            if file and allowed_document(file.filename):
                filename = save_document_file(file, 'resources')
                if filename:
                    resource.file_filename = filename
            else:
                flash('Invalid file format! Only PDF, DOC, XLS, PPT, TXT allowed.', 'danger')
                return redirect(url_for('admin_academic_resources'))
        elif action == 'add':
            flash('Please select a file!', 'danger')
            return redirect(url_for('admin_academic_resources'))
        
        if action == 'add':
            db.session.add(resource)
        
        db.session.commit()
        flash('Academic resource saved successfully!', 'success')
        return redirect(url_for('admin_academic_resources'))
    
    resources_by_class = {}
    for class_name in classes:
        resources_by_class[class_name] = AcademicResource.query.filter_by(class_name=class_name).order_by(AcademicResource.created_at.desc()).all()
    
    return render_template('admin/manage_resources.html', school_info=school_info, resources_by_class=resources_by_class, classes=classes)

@app.route('/admin/resource/<int:resource_id>/delete', methods=['POST'])
@login_required
def delete_academic_resource(resource_id):
    """Delete academic resource"""
    resource = AcademicResource.query.get(resource_id)
    if resource:
        db.session.delete(resource)
        db.session.commit()
        flash('Academic resource deleted successfully!', 'success')
    return redirect(url_for('admin_academic_resources'))

# ========================
# ADMIN FACULTY MANAGEMENT
# ========================

@app.route('/admin/faculty', methods=['GET', 'POST'])
@login_required
def admin_faculty():
    """Manage faculty"""
    if request.method == 'POST':
        action = request.form.get('action')
        faculty_id = request.form.get('faculty_id')
        
        if action == 'add':
            faculty = Faculty()
        else:
            faculty = Faculty.query.get(faculty_id)
            if not faculty:
                flash('Faculty member not found!', 'danger')
                return redirect(url_for('admin_faculty'))
        
        faculty.name = request.form.get('name', '').strip()
        faculty.standard = request.form.get('standard', '').strip()
        faculty.qualification = request.form.get('qualification', '').strip()
        
        # Handle photo upload
        if 'photo' in request.files:
            photo_file = request.files['photo']
            if photo_file and allowed_file(photo_file.filename):
                filename = save_upload_file(photo_file, 'staff')
                if filename:
                    faculty.photo_filename = filename
        
        if action == 'add':
            db.session.add(faculty)
        
        db.session.commit()
        flash('Faculty member saved successfully!', 'success')
        return redirect(url_for('admin_faculty'))
    
    all_faculty = Faculty.query.order_by(Faculty.standard).all()
    return render_template('admin/manage_faculty.html', faculty=all_faculty)

@app.route('/admin/faculty/<int:faculty_id>/delete', methods=['POST'])
@login_required
def delete_faculty(faculty_id):
    """Delete faculty member"""
    faculty = Faculty.query.get(faculty_id)
    if faculty:
        db.session.delete(faculty)
        db.session.commit()
        flash('Faculty member deleted successfully!', 'success')
    return redirect(url_for('admin_faculty'))

# ========================
# ADMIN ADMISSION MANAGEMENT
# ========================

@app.route('/admin/admission', methods=['GET', 'POST'])
@login_required
def admin_admission():
    """Manage admission procedure"""
    admission_info = AdmissionProcedure.query.first()
    
    if request.method == 'POST':
        if not admission_info:
            admission_info = AdmissionProcedure()
        
        admission_info.procedure_text = request.form.get('procedure_text', '').strip()
        admission_info.fee_structure = request.form.get('fee_structure', '').strip()
        
        # Handle documents list
        documents = request.form.get('documents_required', '').strip()
        if documents:
            docs_list = [line.strip() for line in documents.split('\n') if line.strip()]
            admission_info.set_documents_list(docs_list)
        
        if not admission_info.id:
            db.session.add(admission_info)
        
        db.session.commit()
        flash('Admission information updated successfully!', 'success')
        return redirect(url_for('admin_admission'))
    
    if not admission_info:
        admission_info = AdmissionProcedure()
    
    documents_text = '\n'.join(admission_info.get_documents_list()) if admission_info.documents_required else ''
    
    return render_template('admin/manage_admission.html', admission_info=admission_info, documents_text=documents_text)


# ========================
# FILE SERVING
# ========================

@app.route('/uploads/<path:filepath>')
def serve_upload(filepath):
    """Serve uploaded files"""
    return send_from_directory(app.config['UPLOAD_FOLDER'], filepath)

# ========================
# ERROR HANDLERS
# ========================

@app.errorhandler(404)
def page_not_found(e):
    """404 error handler"""
    return render_template('errors/404.html'), 404

@app.errorhandler(500)
def internal_error(e):
    """500 error handler"""
    db.session.rollback()
    return render_template('errors/500.html'), 500

# ========================
# CLI COMMANDS
# ========================

@app.shell_context_processor
def make_shell_context():
    return {
        'db': db,
        'User': User,
        'SchoolInfo': SchoolInfo,
        'Announcement': Announcement,
        'PageBanner': PageBanner,
        'Contact': Contact,
        'Activity': Activity,
        'GalleryImage': GalleryImage,
        'AcademicResource': AcademicResource,
        'Faculty': Faculty,
        'AdmissionProcedure': AdmissionProcedure
    }

@app.cli.command()
def create_admin():
    """Create admin user"""
    username = input('Enter admin username: ').strip()
    password = input('Enter admin password: ').strip()
    email = input('Enter admin email (optional): ').strip() or None
    
    if not username or not password:
        print('Username and password are required!')
        return
    
    if User.query.filter_by(username=username).first():
        print(f'User {username} already exists!')
        return
    
    user = User(username=username, email=email)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    print(f'Admin user {username} created successfully!')

@app.cli.command()
def init_db():
    """Initialize database"""
    db.create_all()
    print('Database initialized!')
    
    # Create default school info if not exists
    if not SchoolInfo.query.first():
        school = SchoolInfo(
            school_name='New Adarsh English Medium School',
            tagline='Excellence in Education',
            address='Jalgaon, Maharashtra',
            email='info@adarshschool.edu.in',
            phone='+91-9999999999'
        )
        db.session.add(school)
        db.session.commit()
        print('Default school information created!')
    
    # Create default banners for new pages if not exist
    page_titles = {
        'activities': 'Activities',
        'gallery': 'Gallery',
        'academic_resources': 'Academic Resources',
        'faculty': 'Faculty',
        'admission': 'Admission Procedure'
    }
    
    for page_name, title in page_titles.items():
        if not PageBanner.query.filter_by(page_name=page_name).first():
            banner = PageBanner(page_name=page_name, overlay_title=title)
            db.session.add(banner)
    
    db.session.commit()
    print('Page banners created!')
    
    # Create default admission procedure if not exists
    if not AdmissionProcedure.query.first():
        admission = AdmissionProcedure(
            procedure_text='Information about admission procedure will be updated soon.',
            fee_structure='Information about fee structure will be updated soon.'
        )
        db.session.add(admission)
        db.session.commit()
        print('Default admission procedure created!')

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, host='0.0.0.0', port=5000)
