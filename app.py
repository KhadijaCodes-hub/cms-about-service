"""
About Page CMS - Flask Backend
Endpoints:
  GET  /about       → Fetch about data
  PUT  /about       → Update about content
  POST /about/upload → Upload image
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import psycopg2
import psycopg2.extras
import os
import uuid
from datetime import datetime
from werkzeug.utils import secure_filename

app = Flask(__name__)
CORS(app)  # Allow all origins for development

# ─── Configuration ──────────────────────────────────────────
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024  # 5 MB limit
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# ─── Database Configuration ─────────────────────────────────
DB_CONFIG = {
    'host':     os.environ.get('DB_HOST', 'localhost'),
    'port':     os.environ.get('DB_PORT', '5432'),
    'dbname':   os.environ.get('DB_NAME', 'cms_db'),
    'user':     os.environ.get('DB_USER', 'postgres'),
    'password': os.environ.get('DB_PASSWORD', 'postgrespass'),
}


def get_db_connection():
    """Create and return a new database connection."""
    conn = psycopg2.connect(**DB_CONFIG)
    conn.autocommit = False
    return conn


def allowed_file(filename):
    """Check if the file extension is allowed."""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


# ─── Validation ─────────────────────────────────────────────
REQUIRED_FIELDS = ['company_name', 'headline', 'description', 'mission', 'vision']

def validate_about_data(data):
    """
    Validate incoming about data.
    Returns (is_valid: bool, errors: list)
    """
    errors = []

    for field in REQUIRED_FIELDS:
        value = data.get(field, '').strip()
        if not value:
            errors.append(f"'{field}' is required and cannot be empty.")

    if data.get('company_name') and len(data['company_name'].strip()) > 255:
        errors.append("'company_name' must not exceed 255 characters.")

    if data.get('headline') and len(data['headline'].strip()) > 500:
        errors.append("'headline' must not exceed 500 characters.")

    return len(errors) == 0, errors


# ─── Routes ─────────────────────────────────────────────────

@app.route('/', methods=['GET'])
def index():
    """Health check."""
    return jsonify({
        'status': 'running',
        'message': 'About Page CMS API is live.',
        'endpoints': {
            'GET  /about': 'Fetch about page data',
            'PUT  /about': 'Update about page data',
            'POST /about/upload': 'Upload an image',
        }
    }), 200


@app.route('/about', methods=['GET'])
def get_about():
    """
    GET /about
    Fetch the single About record from the database.
    """
    try:
        conn = get_db_connection()
        cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

        cursor.execute("SELECT * FROM about ORDER BY id LIMIT 1;")
        row = cursor.fetchone()

        cursor.close()
        conn.close()

        if not row:
            return jsonify({
                'success': False,
                'message': 'No About data found. Please seed the database.',
                'data': None
            }), 404

        # Convert datetime to ISO string for JSON serialization
        about_data = dict(row)
        if about_data.get('updated_at'):
            about_data['updated_at'] = about_data['updated_at'].isoformat()

        return jsonify({
            'success': True,
            'message': 'About data fetched successfully.',
            'data': about_data
        }), 200

    except psycopg2.OperationalError as e:
        return jsonify({
            'success': False,
            'message': 'Database connection failed. Please check your DB settings.',
            'error': str(e)
        }), 500

    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'An unexpected error occurred.',
            'error': str(e)
        }), 500


@app.route('/about', methods=['PUT'])
def update_about():
    """
    PUT /about
    Update the About record. Expects JSON body with:
      company_name, headline, description, mission, vision
      (optional) image_url
    """
    try:
        # Parse JSON body
        if not request.is_json:
            return jsonify({
                'success': False,
                'message': 'Request body must be JSON. Set Content-Type: application/json.',
                'data': None
            }), 400

        data = request.get_json()

        # Validate
        is_valid, errors = validate_about_data(data)
        if not is_valid:
            return jsonify({
                'success': False,
                'message': 'Validation failed.',
                'errors': errors,
                'data': None
            }), 422

        # Extract & sanitize fields
        company_name = data['company_name'].strip()
        headline     = data['headline'].strip()
        description  = data['description'].strip()
        mission      = data['mission'].strip()
        vision       = data['vision'].strip()
        image_url    = data.get('image_url', '').strip() or None

        conn = get_db_connection()
        cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

        # Check if a record exists
        cursor.execute("SELECT id FROM about ORDER BY id LIMIT 1;")
        existing = cursor.fetchone()

        if existing:
            # UPDATE existing record
            cursor.execute("""
                UPDATE about
                SET company_name = %s,
                    headline     = %s,
                    description  = %s,
                    mission      = %s,
                    vision       = %s,
                    image_url    = %s,
                    updated_at   = CURRENT_TIMESTAMP
                WHERE id = %s
                RETURNING *;
            """, (company_name, headline, description, mission, vision, image_url, existing['id']))
        else:
            # INSERT first record
            cursor.execute("""
                INSERT INTO about (company_name, headline, description, mission, vision, image_url)
                VALUES (%s, %s, %s, %s, %s, %s)
                RETURNING *;
            """, (company_name, headline, description, mission, vision, image_url))

        updated_row = cursor.fetchone()
        conn.commit()
        cursor.close()
        conn.close()

        about_data = dict(updated_row)
        if about_data.get('updated_at'):
            about_data['updated_at'] = about_data['updated_at'].isoformat()

        return jsonify({
            'success': True,
            'message': 'About page updated successfully.',
            'data': about_data
        }), 200

    except psycopg2.OperationalError as e:
        return jsonify({
            'success': False,
            'message': 'Database connection failed.',
            'error': str(e)
        }), 500

    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'An unexpected error occurred.',
            'error': str(e)
        }), 500


@app.route('/about/upload', methods=['POST'])
def upload_image():
    """
    POST /about/upload
    Upload an image file. Returns the URL/path of the uploaded file.
    """
    try:
        if 'image' not in request.files:
            return jsonify({
                'success': False,
                'message': "No file found. Send the image with key 'image'.",
            }), 400

        file = request.files['image']

        if file.filename == '':
            return jsonify({
                'success': False,
                'message': 'No file selected.',
            }), 400

        if not allowed_file(file.filename):
            return jsonify({
                'success': False,
                'message': f"File type not allowed. Allowed types: {', '.join(ALLOWED_EXTENSIONS)}",
            }), 400

        # Generate unique filename
        ext = file.filename.rsplit('.', 1)[1].lower()
        unique_name = f"{uuid.uuid4().hex}.{ext}"
        safe_name = secure_filename(unique_name)
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], safe_name)
        file.save(file_path)

        # Return the URL (adjust base URL as needed)
        base_url = request.host_url.rstrip('/')
        image_url = f"{base_url}/uploads/{safe_name}"

        return jsonify({
            'success': True,
            'message': 'Image uploaded successfully.',
            'image_url': image_url,
        }), 200

    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Image upload failed.',
            'error': str(e)
        }), 500


# Serve uploaded files
from flask import send_from_directory

@app.route('/uploads/<filename>')
def serve_upload(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)


# ─── Error Handlers ─────────────────────────────────────────

@app.errorhandler(404)
def not_found(e):
    return jsonify({'success': False, 'message': 'Route not found.'}), 404

@app.errorhandler(405)
def method_not_allowed(e):
    return jsonify({'success': False, 'message': 'Method not allowed.'}), 405

@app.errorhandler(413)
def file_too_large(e):
    return jsonify({'success': False, 'message': 'File too large. Maximum size is 5 MB.'}), 413


# ─── Entry Point ────────────────────────────────────────────
if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)