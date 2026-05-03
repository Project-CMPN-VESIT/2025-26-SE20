from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import json

db = SQLAlchemy()

class User(UserMixin, db.Model):
    """Admin user model"""
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    email = db.Column(db.String(120), unique=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def __repr__(self):
        return f'<User {self.username}>'

class SchoolInfo(db.Model):
    """School information model"""
    id = db.Column(db.Integer, primary_key=True)
    school_name = db.Column(db.String(200), nullable=False, default='New Adarsh English Medium School')
    tagline = db.Column(db.String(300))
    logo = db.Column(db.String(255))
    principal_name = db.Column(db.String(100))
    principal_photo = db.Column(db.String(255))
    principal_message = db.Column(db.Text)
    address = db.Column(db.Text)
    phone = db.Column(db.String(20))
    email = db.Column(db.String(100))
    website = db.Column(db.String(200))
    established_year = db.Column(db.String(10))
    about_text = db.Column(db.Text)
    mission = db.Column(db.Text)
    vision = db.Column(db.Text)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<SchoolInfo {self.school_name}>'

class Announcement(db.Model):
    """School announcements model"""
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    announcement_date = db.Column(db.Date, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<Announcement {self.title}>'

class PageBanner(db.Model):
    """Page background banner model"""
    id = db.Column(db.Integer, primary_key=True)
    page_name = db.Column(db.String(100), unique=True, nullable=False)
    background_image = db.Column(db.String(255))
    overlay_title = db.Column(db.String(200))
    overlay_subtitle = db.Column(db.String(300))
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<PageBanner {self.page_name}>'

class HomePageSection(db.Model):
    """Home page editable sections model"""
    id = db.Column(db.Integer, primary_key=True)
    section_name = db.Column(db.String(100), unique=True, nullable=False)  # about, stats, announcements, etc.
    title = db.Column(db.String(200))
    description = db.Column(db.Text)
    icon = db.Column(db.String(50))  # Font Awesome icon class
    button_text = db.Column(db.String(100))
    button_link = db.Column(db.String(255))
    image_filename = db.Column(db.String(255))
    is_visible = db.Column(db.Boolean, default=True)
    display_order = db.Column(db.Integer, default=0)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<HomePageSection {self.section_name}>'

class Contact(db.Model):
    """Contact messages model"""
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20))
    message = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    read = db.Column(db.Boolean, default=False)
    
    def __repr__(self):
        return f'<Contact {self.name}>'

class Activity(db.Model):
    """Activities model with categories"""
    id = db.Column(db.Integer, primary_key=True)
    category = db.Column(db.String(100), nullable=False)  # e.g., 'Celebration of Special Days', 'Competition for Pre-Primary', etc.
    activity_date = db.Column(db.Date, nullable=False)
    description = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<Activity {self.category} - {self.activity_date}>'

class GalleryImage(db.Model):
    """Gallery images model"""
    id = db.Column(db.Integer, primary_key=True)
    image_filename = db.Column(db.String(255), nullable=False)
    title = db.Column(db.String(200))
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<GalleryImage {self.title}>'

class AcademicResource(db.Model):
    """Academic resources (notes) model"""
    id = db.Column(db.Integer, primary_key=True)
    class_name = db.Column(db.String(50), nullable=False)  # Playgroup, Nursery, Jr KG, Sr KG, Std 1-10
    title = db.Column(db.String(200), nullable=False)
    file_filename = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<AcademicResource {self.class_name} - {self.title}>'

class Faculty(db.Model):
    """Faculty members model"""
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    standard = db.Column(db.String(50), nullable=False)  # Class they teach
    photo_filename = db.Column(db.String(255))
    qualification = db.Column(db.String(200))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<Faculty {self.name}>'

class AdmissionProcedure(db.Model):
    """Admission procedure, documents, and fee structure"""
    id = db.Column(db.Integer, primary_key=True)
    procedure_text = db.Column(db.Text)
    documents_required = db.Column(db.Text)  # Stored as JSON string
    fee_structure = db.Column(db.Text)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<AdmissionProcedure>'
    
    def get_documents_list(self):
        """Get documents as list"""
        if self.documents_required:
            try:
                return json.loads(self.documents_required)
            except:
                return []
        return []
    
    def set_documents_list(self, docs_list):
        """Set documents from list"""
        self.documents_required = json.dumps(docs_list)
