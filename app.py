import os
import tempfile
import functools
import hmac
from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_restful import Resource, Api, reqparse, fields, marshal_with, abort
from werkzeug.datastructures import FileStorage
from datetime import datetime
import spacy
from transformers import pipeline
import torch
from lxml import etree
from marshmallow import Schema, fields as ma_fields, validate, ValidationError
from sqlalchemy import UniqueConstraint, Index
from sqlalchemy.exc import IntegrityError

# --- Import your updated custom modules ---
# These will be modified to accept pre-loaded models
from clo_extractor import clo_extractor
from clo_mapper import clo_mapper

# --- App and Database Configuration ---
app = Flask(__name__)
api = Api(app)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///cloi_api.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max upload
db = SQLAlchemy(app)


# --- Token-based Authentication ---
def require_api_token(f):
    """Decorator that requires a valid API token in the Authorization header."""
    @functools.wraps(f)
    def decorated(*args, **kwargs):
        auth_header = request.headers.get('Authorization', '')
        if not auth_header.startswith('Bearer '):
            return {'error': 'Missing or malformed Authorization header. Expected: Bearer <token>'}, 401
        token = auth_header[7:]  # Strip 'Bearer ' prefix
        expected_token = os.environ.get('ADAPTIVE_LEARNING_API_TOKEN')
        if not expected_token:
            return {'error': 'Server misconfiguration: API token not set'}, 500
        if not hmac.compare_digest(token, expected_token):
            return {'error': 'Invalid API token'}, 401
        return f(*args, **kwargs)
    return decorated


# --- JSON Error Handlers ---
@app.errorhandler(400)
def bad_request(e):
    return {'error': 'Bad Request', 'message': str(e.description)}, 400

@app.errorhandler(401)
def unauthorized(e):
    return {'error': 'Unauthorized', 'message': str(e.description)}, 401

@app.errorhandler(404)
def not_found(e):
    return {'error': 'Not Found', 'message': str(e.description)}, 404

@app.errorhandler(409)
def conflict(e):
    return {'error': 'Conflict', 'message': str(e.description)}, 409

@app.errorhandler(413)
def request_entity_too_large(e):
    return {'error': 'File Too Large', 'message': 'Upload exceeds maximum size of 16MB'}, 413

@app.errorhandler(500)
def internal_error(e):
    return {'error': 'Internal Server Error', 'message': 'An unexpected error occurred'}, 500

@app.errorhandler(503)
def service_unavailable(e):
    return {'error': 'Service Unavailable', 'message': str(e.description)}, 503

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

class EngagementEvent(db.Model):
    __tablename__ = 'engagement_events'
    id = db.Column(db.Integer, primary_key=True)
    event_type = db.Column(db.String(50), nullable=False)
    timestamp = db.Column(db.Integer, nullable=False)
    user_id = db.Column(db.Integer, nullable=False)
    course_id = db.Column(db.Integer, nullable=True)
    module_id = db.Column(db.Integer, nullable=True)
    context = db.Column(db.JSON, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    __table_args__ = (
        UniqueConstraint('timestamp', 'user_id', 'event_type', 'module_id', name='uq_engagement_event'),
    )
    def __repr__(self):
        return f"<EngagementEvent {self.event_type} u{self.user_id} t{self.timestamp}>"

class QuestionCLOMapping(db.Model):
    __tablename__ = 'question_clo_mappings'
    id = db.Column(db.Integer, primary_key=True)
    question_id = db.Column(db.Integer, nullable=False, index=True)
    course_id = db.Column(db.Integer, nullable=False, index=True)
    clo_id = db.Column(db.Integer, nullable=False, index=True)
    clo_text = db.Column(db.Text, nullable=False)
    confidence_score = db.Column(db.Float, nullable=False)
    blooms_level = db.Column(db.String(50), nullable=False)
    blooms_confidence = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), nullable=False, default='unverified', index=True)
    question_text = db.Column(db.Text, nullable=True)
    question_name = db.Column(db.String(500), nullable=True)
    all_candidates = db.Column(db.JSON, nullable=True)
    reviewed_by = db.Column(db.Integer, nullable=True)
    reviewed_at = db.Column(db.Integer, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    __table_args__ = (
        UniqueConstraint('question_id', 'course_id', name='uq_question_clo_mapping'),
    )
    def __repr__(self):
        return f"<QuestionCLOMapping q{self.question_id} -> CLO{self.clo_id} ({self.status})>"


# --- Marshmallow Schemas ---
class EngagementEventSchema(Schema):
    event_type = ma_fields.Str(required=True, validate=validate.OneOf(['login', 'module_completion', 'module_viewed']))
    timestamp = ma_fields.Int(required=True)
    user_id = ma_fields.Int(required=True)
    course_id = ma_fields.Int(load_default=None, allow_none=True)
    module_id = ma_fields.Int(load_default=None, allow_none=True)
    context = ma_fields.Dict(load_default=None, allow_none=True)

class EngagementEventBatchSchema(Schema):
    events = ma_fields.List(ma_fields.Nested(EngagementEventSchema), required=True)

class QuestionClassifyCLOSchema(Schema):
    question_text = ma_fields.Str(required=True)
    clo_texts = ma_fields.List(ma_fields.Str(), required=True)
    confidence_threshold = ma_fields.Float(load_default=0.5)

class QuestionSchema(Schema):
    question_id = ma_fields.Int(required=True)
    question_text = ma_fields.Str(required=True)
    question_name = ma_fields.Str(load_default='')

class QuestionClassifyBatchSchema(Schema):
    questions = ma_fields.List(ma_fields.Nested(QuestionSchema), required=True)
    clo_texts = ma_fields.List(ma_fields.Str(), required=True)
    clo_ids = ma_fields.List(ma_fields.Int(), required=True)
    course_id = ma_fields.Int(required=True)
    confidence_threshold = ma_fields.Float(load_default=0.5)

class AnswerSchema(Schema):
    text = ma_fields.Str(required=True)
    fraction = ma_fields.Str(required=True)
    feedback = ma_fields.Str(load_default='')

class MoodleQuestionSchema(Schema):
    name = ma_fields.Str(required=True)
    questiontext = ma_fields.Str(required=True)
    qtype = ma_fields.Str(required=True, validate=validate.OneOf(['multichoice', 'truefalse', 'shortanswer']))
    answers = ma_fields.List(ma_fields.Nested(AnswerSchema), load_default=[])
    clo_id = ma_fields.Int(required=True)
    clo_text = ma_fields.Str(load_default='')
    blooms_level = ma_fields.Str(load_default='')

class MoodleXMLExportSchema(Schema):
    questions = ma_fields.List(ma_fields.Nested(MoodleQuestionSchema), required=True)


# --- Time-on-Task Calculation ---
def calculate_time_on_task(user_id, course_id, module_id=None, start_date=None, end_date=None):
    """
    Estimate time-on-task from page view patterns (ENG-04).
    Algorithm: consecutive module_viewed events, delta capped at 30-min idle timeout.
    Returns int seconds.
    """
    IDLE_TIMEOUT = 30 * 60  # 30 minutes in seconds

    query = EngagementEvent.query.filter(
        EngagementEvent.event_type == 'module_viewed',
        EngagementEvent.user_id == user_id,
        EngagementEvent.course_id == course_id
    )
    if module_id:
        query = query.filter(EngagementEvent.module_id == module_id)
    if start_date:
        query = query.filter(EngagementEvent.timestamp >= int(start_date.timestamp()))
    if end_date:
        query = query.filter(EngagementEvent.timestamp <= int(end_date.timestamp()))

    events = query.order_by(EngagementEvent.timestamp.asc()).all()
    if len(events) < 2:
        return 0

    total_time = 0
    for i in range(len(events) - 1):
        delta = events[i + 1].timestamp - events[i].timestamp
        if 0 < delta <= IDLE_TIMEOUT:
            total_time += delta
    return total_time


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
    method_decorators = [require_api_token]

    @marshal_with(clo_fields)
    def patch(self, clo_id):
        args = clo_verification_parser.parse_args()
        clo = CLO.query.get_or_404(clo_id, description=f"CLO with ID {clo_id} not found.")
        clo.verified = args['verified']
        db.session.commit()
        return clo

# Resource for CLO Extraction
class CLOExtractorResource(Resource):
    method_decorators = [require_api_token]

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
    method_decorators = [require_api_token]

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

# Resource for Engagement Event Ingestion (Single)
class EngagementEventResource(Resource):
    method_decorators = [require_api_token]
    def post(self):
        schema = EngagementEventSchema()
        try:
            data = schema.load(request.get_json())
        except ValidationError as err:
            return {'error': 'Validation error', 'messages': err.messages}, 400
        event = EngagementEvent(**data)
        try:
            db.session.add(event)
            db.session.commit()
            return {'status': 'created', 'id': event.id}, 201
        except IntegrityError:
            db.session.rollback()
            return {'status': 'duplicate', 'message': 'Event already recorded'}, 200

# Resource for Engagement Event Ingestion (Batch)
class EngagementEventBatchResource(Resource):
    method_decorators = [require_api_token]
    def post(self):
        schema = EngagementEventBatchSchema()
        try:
            data = schema.load(request.get_json())
        except ValidationError as err:
            return {'error': 'Validation error', 'messages': err.messages}, 400
        events = data['events']
        inserted = 0
        duplicates = 0
        try:
            db.session.bulk_insert_mappings(EngagementEvent, events)
            db.session.commit()
            inserted = len(events)
        except IntegrityError:
            db.session.rollback()
            for event_data in events:
                event = EngagementEvent(**event_data)
                try:
                    db.session.add(event)
                    db.session.commit()
                    inserted += 1
                except IntegrityError:
                    db.session.rollback()
                    duplicates += 1
        return {'status': 'batch_processed', 'inserted': inserted, 'duplicates': duplicates, 'total': len(events)}, 201

# Resource for Engagement Query
class EngagementQueryResource(Resource):
    method_decorators = [require_api_token]

    def get(self):
        """Query engagement events with filters."""
        user_id = request.args.get('user_id', type=int)
        course_id = request.args.get('course_id', type=int)
        clo_id = request.args.get('clo_id', type=int)
        start_date_str = request.args.get('start_date')
        end_date_str = request.args.get('end_date')
        event_type = request.args.get('event_type')
        include_tot = request.args.get('include_time_on_task', '').lower() in ('true', '1', 'yes')

        query = EngagementEvent.query

        if user_id:
            query = query.filter(EngagementEvent.user_id == user_id)
        if course_id:
            query = query.filter(EngagementEvent.course_id == course_id)
        if event_type:
            query = query.filter(EngagementEvent.event_type == event_type)

        start_date = None
        end_date = None
        if start_date_str:
            try:
                start_date = datetime.fromisoformat(start_date_str)
                query = query.filter(EngagementEvent.timestamp >= int(start_date.timestamp()))
            except ValueError:
                return {'error': 'Invalid start_date format. Use ISO 8601 (e.g., 2026-01-01)'}, 400
        if end_date_str:
            try:
                end_date = datetime.fromisoformat(end_date_str)
                query = query.filter(EngagementEvent.timestamp <= int(end_date.timestamp()))
            except ValueError:
                return {'error': 'Invalid end_date format. Use ISO 8601 (e.g., 2026-12-31)'}, 400

        # CLO filtering via Activity.mapped_clos
        if clo_id:
            matching_activities = Activity.query.filter(Activity.mapped_clos.isnot(None)).all()
            clo_label = f"CLO {clo_id}"
            clo_module_ids = [
                a.id for a in matching_activities
                if isinstance(a.mapped_clos, list) and clo_label in a.mapped_clos
            ]
            if clo_module_ids:
                query = query.filter(EngagementEvent.module_id.in_(clo_module_ids))
            else:
                return {'events': [], 'count': 0}, 200

        events = query.order_by(EngagementEvent.timestamp.desc()).limit(1000).all()

        result = {
            'events': [
                {
                    'id': e.id,
                    'event_type': e.event_type,
                    'user_id': e.user_id,
                    'course_id': e.course_id,
                    'module_id': e.module_id,
                    'timestamp': e.timestamp,
                    'context': e.context,
                }
                for e in events
            ],
            'count': len(events),
        }

        if include_tot and user_id and course_id:
            result['time_on_task_seconds'] = calculate_time_on_task(
                user_id=user_id, course_id=course_id,
                start_date=start_date, end_date=end_date
            )

        return result, 200

# --- API Endpoint Registration ---
api.add_resource(CLOResource, '/api/clos/<int:clo_id>')
api.add_resource(CLOExtractorResource, '/api/courses/<int:course_id>/extract-clos')
api.add_resource(CLOMapperResource, '/api/courses/<int:course_id>/map-activities')
api.add_resource(EngagementEventResource, '/api/engagement/events')
api.add_resource(EngagementEventBatchResource, '/api/engagement/events/batch')
api.add_resource(EngagementQueryResource, '/api/engagement/query')

@app.route('/api/demo-extract', methods=['POST'])
@require_api_token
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
    return {'status': 'ok', 'service': 'CLO Extraction and Mapping API'}

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    # TODO: Control debug mode via environment variable for production
    app.run(debug=True, port=8000)
