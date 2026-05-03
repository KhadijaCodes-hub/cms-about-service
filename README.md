# About Page CMS

A lightweight Flask-based Content Management System for managing company "About" pages with PostgreSQL backend and image upload functionality.

## Features

- **REST API** for managing about page content
- **PostgreSQL database** with automatic timestamp tracking
- **Image upload** with file validation (5MB limit, PNG/JPG/JPEG/GIF/WebP)
- **CORS enabled** for cross-origin requests
- **Secure file handling** with werkzeug

## Tech Stack

- **Backend:** Flask 3.0.3
- **Database:** PostgreSQL
- **File Upload:** Werkzeug
- **CORS Support:** flask-cors
- **Database Driver:** psycopg2

## Installation

### Prerequisites
- Python 3.8+
- PostgreSQL

### Setup

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Set up database:**
   ```bash
   python setup_db.py
   ```

3. **Configure environment variables:**
   ```bash
   DB_HOST=localhost
   DB_PORT=5432
   DB_NAME=cms_db
   DB_USER=postgres
   DB_PASSWORD=postgrespass
   ```

## API Endpoints

### GET `/about`
Fetch about page content
- **Response:** JSON with company info (name, headline, description, mission, vision, image_url)

### PUT `/about`
Update about page content
- **Request Body:** JSON with fields to update
- **Response:** Updated content

### POST `/about/upload`
Upload company image
- **File:** Single image file (PNG, JPG, JPEG, GIF, WebP)
- **Max Size:** 5MB
- **Response:** Image URL

## Database Schema

**Table:** `about`
- `id` (SERIAL PRIMARY KEY)
- `company_name` (VARCHAR 255)
- `headline` (VARCHAR 500)
- `description` (TEXT)
- `mission` (TEXT)
- `vision` (TEXT)
- `image_url` (TEXT)
- `updated_at` (TIMESTAMP - auto-updated)

## Running the Application

```bash
python app.py
```

The server will start on `http://localhost:5000`

## Project Structure

```
├── app.py              # Main Flask application
├── setup_db.py         # Database initialization
├── schema.sql          # Database schema
├── requirements.txt    # Python dependencies
├── about.html          # Frontend template
├── admin.html          # Admin interface
└── uploads/            # Image storage directory
```

## Sample Data

The database comes pre-seeded with sample company data:
- **Company:** TechVision Inc.
- **Founded:** 2015
- **Team Size:** 200+
- **Clients:** 500+

## License

MIT
