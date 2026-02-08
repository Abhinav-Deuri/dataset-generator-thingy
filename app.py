import os
import tempfile
from flask import Flask, request
from flask_sqlalchemy import SQLAlchemy
from flask_restful import Resource, Api, reqparse, fields, marshal_with, abort
from werkzeug.datastructures import FileStorage
from datetime import datetime
import spacy
from transformers import pipeline

# --- Import your updated custom modules ---
# These will be modified to accept pre-loaded models
from clo_extractor import clo_extractor
from clo_mapper import clo_mapper

# --- App and Database Configuration ---
app = Flask(__name__)
api = Api(app)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///cloi_api.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# --- Pre-load Models for Performance ---
# Load heavy models once when the app starts
print("Loading NLP models...")
try:
    NLP_SPACY = spacy.blank("en")
    CLASSIFIER_PIPELINE = pipeline("zero-shot-classification", model="facebook/bart-large-mnli")
    print("NLP models loaded successfully.")
except Exception as e:
    print(f"Error loading NLP models: {e}")
    NLP_SPACY = None
    CLASSIFIER_PIPELINE = None


# --- Database Models ---
class Course(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False, unique=True)
    clos = db.relationship('CLO', backref='course', lazy=True, cascade='all, delete-orphan')
    activities = db.relationship('Activity', backref='course', lazy=True, cascade='all, delete-orphan')

    def __repr__(self):
        return f"<Course {self.name}>"

class CLO(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(db.Integer, db.ForeignKey('course.id'), nullable=False)
    text = db.Column(db.Text, nullable=False)
    blooms_level = db.Column(db.String(100))
    confidence_score = db.Column(db.Float)
    verified = db.Column(db.Boolean, default=False)

    def __repr__(self):
        return f"<CLO {self.id} for Course {self.course_id}>"

class Activity(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(db.Integer, db.ForeignKey('course.id'), nullable=False)
    item = db.Column(db.Text, nullable=False)
    mapped_clos = db.Column(db.JSON, nullable=False)
    scores = db.Column(db.JSON, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<Activity {self.id} for Course {self.course_id}>"


# --- Request Parsers ---
course_parser = reqparse.RequestParser()
course_parser.add_argument('name', type=str, required=True, help='Course name cannot be blank')

file_upload_parser = reqparse.RequestParser()
file_upload_parser.add_argument('pdf', type=FileStorage, location='files', required=True, help='PDF file is required')

clo_verification_parser = reqparse.RequestParser()
clo_verification_parser.add_argument('verified', type=bool, required=True, help='Verification status is required')


# --- Response Marshalling Fields ---
clo_fields = {
    'id': fields.Integer,
    'course_id': fields.Integer,
    'text': fields.String,
    'blooms_level': fields.String,
    'confidence_score': fields.Float,
    'verified': fields.Boolean
}

activity_fields = {
    'id': fields.Integer,
    'course_id': fields.Integer,
    'item': fields.String,
    'mapped_clos': fields.List(fields.String),
    'scores': fields.List(fields.Float),
    'created_at': fields.DateTime(dt_format='iso8601')
}

course_fields = {
    'id': fields.Integer,
    'name': fields.String,
    'clos': fields.List(fields.Nested(clo_fields)),
    'activities': fields.List(fields.Nested(activity_fields))
}


# --- Helper Function to Get or Create Course ---
def get_or_create_course(course_id, course_name=None):
    course = Course.query.get(course_id)
    if not course:
        # If a name is provided, use it. Otherwise, create a placeholder.
        if not course_name:
            course_name = f"Course {course_id}"
        
        # Check if a course with this name already exists to avoid unique constraint errors
        existing_course_by_name = Course.query.filter_by(name=course_name).first()
        if existing_course_by_name:
             abort(409, message=f"A course with the name '{course_name}' already exists with a different ID.")

        course = Course(id=course_id, name=course_name)
        db.session.add(course)
        db.session.commit()
        course = Course.query.get(course_id) # Re-fetch to get the object in the session
    return course

# --- API Resources ---

# Resource for managing a single CLO (for verification)
class CLOResource(Resource):
    @marshal_with(clo_fields)
    def patch(self, clo_id):
        args = clo_verification_parser.parse_args()
        clo = CLO.query.get_or_404(clo_id, description=f"CLO with ID {clo_id} not found.")
        clo.verified = args['verified']
        db.session.commit()
        return clo

# Resource for CLO Extraction
class CLOExtractorResource(Resource):
    @marshal_with(clo_fields)
    def post(self, course_id):
        if not NLP_SPACY or not CLASSIFIER_PIPELINE:
            abort(503, message="NLP models are not available.")
            
        # Get course name from the request, sent by Moodle
        course_name_parser = reqparse.RequestParser()
        course_name_parser.add_argument('coursename', type=str, required=True)
        course_args = course_name_parser.parse_args()

        course = get_or_create_course(course_id, course_args['coursename'])
        
        args = file_upload_parser.parse_args()
        pdf_file = args['pdf']

        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as temp_pdf:
            pdf_file.save(temp_pdf.name)
            temp_pdf_path = temp_pdf.name
        
        try:
            # Pass pre-loaded models to the extractor function
            extracted_data = clo_extractor(pdf_path=temp_pdf_path, nlp=NLP_SPACY, classifier=CLASSIFIER_PIPELINE)
            
            # Clear existing UNVERIFIED CLOs for this course before adding new ones
            CLO.query.filter_by(course_id=course_id, verified=False).delete()

            new_clos = []
            for item in extracted_data:
                clo = CLO(
                    course_id=course.id,
                    text=item['clo'],
                    blooms_level=item['blooms_levels'],
                    confidence_score=item['confidence_score'],
                    verified=False # Always start as unverified
                )
                db.session.add(clo)
                new_clos.append(clo)
            
            db.session.commit()
            return new_clos, 201
        finally:
            os.unlink(temp_pdf_path)

# Resource for CLO Mapping
class CLOMapperResource(Resource):
    @marshal_with(activity_fields)
    def post(self, course_id):
        if not NLP_SPACY or not CLASSIFIER_PIPELINE:
            abort(503, message="NLP models are not available.")

        course = Course.query.get_or_404(course_id, description=f"Course with ID {course_id} not found.")
        
        # Fetch only VERIFIED CLOs for mapping
        clos_from_db = CLO.query.filter_by(course_id=course_id, verified=True).all()
        if not clos_from_db:
            abort(400, message=f"No verified CLOs found for course {course_id}. Please extract and verify CLOs first.")
        
        clo_texts = [clo.text for clo in clos_from_db]

        args = file_upload_parser.parse_args()
        pdf_file = args['pdf']

        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as temp_pdf:
            pdf_file.save(temp_pdf.name)
            temp_pdf_path = temp_pdf.name
        
        try:
            # Pass pre-loaded models to the mapper function
            mapped_data = clo_mapper(pdf_path=temp_pdf_path, clos=clo_texts, nlp=NLP_SPACY, classifier=CLASSIFIER_PIPELINE)

            new_activities = []
            for item in mapped_data:
                activity = Activity(
                    course_id=course.id,
                    item=item['item'],
                    mapped_clos=item['mapped_clos'],
                    scores=item['scores']
                )
                db.session.add(activity)
                new_activities.append(activity)
            
            db.session.commit()
            return new_activities, 201
        finally:
            os.unlink(temp_pdf_path)

# --- API Endpoint Registration ---
api.add_resource(CLOResource, '/api/clos/<int:clo_id>')
api.add_resource(CLOExtractorResource, '/api/courses/<int:course_id>/extract-clos')
api.add_resource(CLOMapperResource, '/api/courses/<int:course_id>/map-activities')

@app.route('/api/demo-extract', methods=['POST'])
def demo_extract():
    data = request.get_json()

    if not data or 'pdf_base64' not in data or 'course_id' not in data or 'coursename' not in data:
        return {"error": "Missing 'pdf_base64', 'course_id', or 'coursename'"}, 400

    from base64 import b64decode
    import tempfile

    course_id = data['course_id']
    coursename = data['coursename']

    # Decode and save PDF
    pdf_bytes = b64decode(data['pdf_base64'])
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as temp_pdf:
        temp_pdf.write(pdf_bytes)
        temp_pdf_path = temp_pdf.name

    try:
        course = get_or_create_course(course_id, coursename)
        extracted_data = clo_extractor(pdf_path=temp_pdf_path, nlp=NLP_SPACY, classifier=CLASSIFIER_PIPELINE)

        CLO.query.filter_by(course_id=course_id, verified=False).delete()

        new_clos = []
        for item in extracted_data:
            clo = CLO(
                course_id=course.id,
                text=item['clo'],
                blooms_level=item['blooms_levels'],
                confidence_score=item['confidence_score'],
                verified=False
            )
            db.session.add(clo)
            new_clos.append({
                'clo': clo.text,
                'blooms_level': clo.blooms_level,
                'confidence_score': clo.confidence_score
            })

        db.session.commit()
        return {"clos": new_clos}
    finally:
        os.unlink(temp_pdf_path)

@app.route('/')
def index():
    return "<h1>CLO Extraction and Mapping API</h1><p>Service is running.</p>"

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, port=8000)
