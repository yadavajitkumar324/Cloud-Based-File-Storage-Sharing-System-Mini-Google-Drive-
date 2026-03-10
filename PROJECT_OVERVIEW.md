# MiniDrive - Project Overview

## Complete File Storage & Sharing Platform

**Version:** 1.0  
**Status:** Production Ready  
**Tech Stack:** Flask + AWS S3 + AWS Cognito + SQLite

---

## Table of Contents

1. [Architecture Overview](#architecture-overview)
2. [File Structure](#file-structure)
3. [Core Components](#core-components)
4. [Data Flow](#data-flow)
5. [Security Model](#security-model)
6. [API Reference](#api-reference)
7. [Database Schema](#database-schema)
8. [Deployment Options](#deployment-options)

---

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                         USER BROWSER                         │
│              (HTML/CSS/JavaScript/Bootstrap)                  │
└──────────────────┬──────────────────────────────────────────┘
                   │ HTTP/HTTPS
                   ↓
┌─────────────────────────────────────────────────────────────┐
│                      FLASK APPLICATION                       │
│                                                               │
│  ┌─────────────┐  ┌──────────────┐  ┌──────────────┐       │
│  │   Routes    │  │  Auth Layer  │  │  Services    │       │
│  │  (app.py)   │←→│ Flask-Login  │←→│  S3/Cognito  │       │
│  └─────────────┘  └──────────────┘  └──────────────┘       │
│         ↓                                    ↓                │
│  ┌─────────────────────────────────────────────────┐        │
│  │            SQLite Database Layer                 │        │
│  │              (File Metadata)                     │        │
│  └─────────────────────────────────────────────────┘        │
└──────────────┬──────────────────────────┬───────────────────┘
               │                          │
               ↓                          ↓
    ┌──────────────────┐      ┌──────────────────┐
    │   AWS COGNITO    │      │     AWS S3       │
    │  (User Auth)     │      │  (File Storage)  │
    └──────────────────┘      └──────────────────┘
```

### Key Design Principles:

1. **Separation of Concerns:** Services layer abstracts AWS interactions
2. **Stateless Authentication:** JWT tokens from Cognito
3. **Secure File Access:** All S3 access via presigned URLs
4. **Metadata Separation:** File metadata in SQLite, actual files in S3
5. **User Isolation:** Files organized by Cognito user ID

---

## File Structure

```
miniGoogDrive/
│
├── 📄 app.py                      # Main Flask application (280 lines)
│   ├── Application factory pattern
│   ├── Route definitions
│   ├── User authentication flow
│   └── File operations (upload/download/delete/share)
│
├── 📄 config.py                   # Configuration management (30 lines)
│   ├── Environment variable loading
│   ├── AWS credentials
│   └── Application settings
│
├── 📄 requirements.txt            # Python dependencies (6 packages)
│   ├── flask==3.0.2
│   ├── flask-login==0.6.3
│   ├── boto3==1.34.51
│   ├── python-dotenv==1.0.1
│   ├── werkzeug==3.0.1
│   └── blinker==1.7.0
│
├── 📄 Dockerfile                  # Container definition
├── 📄 docker-compose.yml          # Docker orchestration
├── 📄 .env.example               # Environment template
├── 📄 .gitignore                 # Git exclusions
├── 📄 .dockerignore              # Docker exclusions
│
├── 📄 README.md                   # Main documentation (900 lines)
├── 📄 SETUP_GUIDE.md             # Step-by-step setup (600 lines)
├── 📄 PROJECT_OVERVIEW.md        # This file
│
├── 📄 test_aws.py                # AWS connectivity tester (200 lines)
├── 📄 setup.bat                  # Windows setup script
├── 📄 setup.sh                   # Linux/macOS setup script
│
├── 📁 static/                     # Frontend assets
│   ├── 📁 css/
│   │   └── 📄 style.css          # Application styles (200 lines)
│   │       ├── Authentication page styles
│   │       ├── Register/Login forms
│   │       ├── Gradient backgrounds
│   │       └── Responsive design
│   │
│   └── 📁 js/
│       ├── 📄 app.js             # Dashboard functionality (250 lines)
│       │   ├── Drag-and-drop upload
│       │   ├── File type icon detection
│       │   ├── Search functionality
│       │   ├── Share link generation
│       │   └── Mobile sidebar toggle
│       │
│       ├── 📄 login.js           # Login validation (50 lines)
│       └── 📄 register.js        # Register validation (100 lines)
│           ├── Password strength meter
│           ├── Confirm password check
│           └── Real-time validation
│
├── 📁 templates/                  # Jinja2 HTML templates
│   ├── 📄 login.html             # Login page (150 lines)
│   │   ├── Email/password form
│   │   ├── Colorful gradient design
│   │   └── Client-side validation
│   │
│   ├── 📄 register.html          # Registration page (200 lines)
│   │   ├── Split-screen layout
│   │   ├── Feature benefits panel
│   │   ├── Password strength indicator
│   │   └── Form validation
│   │
│   └── 📄 dashboard.html         # Main dashboard (320 lines)
│       ├── Sidebar navigation
│       ├── Storage usage indicator
│       ├── Drag-drop upload zone
│       ├── File list table
│       ├── Search functionality
│       └── Mobile responsive layout
│
├── 📁 services/                   # Business logic layer
│   ├── 📄 __init__.py            # Package marker
│   │
│   ├── 📄 auth_service.py        # AWS Cognito integration (80 lines)
│   │   ├── User registration
│   │   ├── User authentication
│   │   ├── Secret hash generation
│   │   └── Token management
│   │
│   └── 📄 s3_service.py          # AWS S3 integration (60 lines)
│       ├── File upload with size tracking
│       ├── File deletion
│       ├── Presigned URL generation (download)
│       ├── Presigned URL generation (share)
│       └── Bucket access validation
│
└── 📁 database/                   # Data persistence layer
    ├── 📄 __init__.py            # Package marker
    │
    ├── 📄 models.py              # SQLite ORM (90 lines)
    │   ├── Database initialization
    │   ├── File metadata CRUD operations
    │   ├── User file listing
    │   └── Connection management
    │
    └── 📄 app.db                 # SQLite database (created at runtime)
        └── Table: files
            ├── id (INTEGER PRIMARY KEY)
            ├── owner_id (TEXT, Cognito user ID)
            ├── filename (TEXT)
            ├── s3_key (TEXT UNIQUE)
            ├── file_size (INTEGER, bytes)
            └── uploaded_at (TEXT, UTC timestamp)
```

---

## Core Components

### 1. Authentication Layer (`auth_service.py`)

**Purpose:** Handle all AWS Cognito authentication operations

**Key Functions:**
- `register_user(email, password)` → Registers new user with Cognito
- `authenticate_user(email, password)` → Returns JWT tokens (IdToken, AccessToken)
- `_secret_hash(username)` → Generates HMAC-SHA256 hash for client secret

**Authentication Flow:**
```
1. User submits email/password
2. AuthService generates SECRET_HASH if required
3. Calls Cognito InitiateAuth with USER_PASSWORD_AUTH flow
4. Returns IdToken, AccessToken, RefreshToken
5. IdToken stored in session for user identification
6. Flask-Login creates session cookie
```

**Security Features:**
- Client secret HMAC verification
- Password policy enforcement (Cognito-side)
- Token-based authentication
- No password storage in application

### 2. Storage Layer (`s3_service.py`)

**Purpose:** Manage all AWS S3 file operations

**Key Functions:**
- `upload_fileobj(file_obj, key, content_type)` → Upload file, return size
- `delete_file(key)` → Remove file from S3
- `generate_download_url(key, expires_in)` → Create presigned GET URL
- `generate_share_url(key, expires_in)` → Create temporary share link

**File Organization:**
```
S3 Bucket Structure:
{bucket}/
  ├── {user_id_1}/
  │   ├── {uuid1}_{filename1.pdf}
  │   ├── {uuid2}_{filename2.jpg}
  │   └── ...
  ├── {user_id_2}/
  │   └── ...
```

**Security Features:**
- Private bucket (no public access)
- Files prefixed with user ID (isolation)
- Presigned URLs for access (time-limited)
- Content-Type preservation

### 3. Database Layer (`models.py`)

**Purpose:** Store and query file metadata

**Database Schema:**
```sql
CREATE TABLE files (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    owner_id TEXT NOT NULL,           -- Cognito sub (user ID)
    filename TEXT NOT NULL,            -- Original filename
    s3_key TEXT NOT NULL UNIQUE,       -- S3 object key
    file_size INTEGER NOT NULL,        -- Size in bytes
    uploaded_at TEXT NOT NULL          -- UTC timestamp
);
```

**Key Functions:**
- `init_db(path)` → Create tables if not exist
- `add_file_metadata(...)` → Insert new file record
- `list_files_by_owner(owner_id)` → Get user's files
- `get_file_by_id(file_id)` → Fetch single file metadata
- `delete_file_by_id(file_id)` → Remove file record

**Why SQLite?**
- Lightweight (no separate database server)
- Perfect for metadata (structured data)
- ACID compliance
- Easy backup (single file)
- Sufficient for small-medium scale

### 4. Frontend Architecture

**Template Inheritance:**
```
base.html (if existed)
├── login.html
├── register.html
└── dashboard.html
```

**JavaScript Modules:**

**app.js** - Dashboard functionality
- `setFileTypeIcons()` - Auto-detect and colorize icons
- `bindDragDrop()` - Handle drag-and-drop uploads
- `bindSearch()` - Live file search
- `bindSidebarToggle()` - Mobile menu
- `uploadForm.submit()` - XHR upload with progress

**login.js** - Login validation
- Email format validation
- Password requirement check
- Form submission handling

**register.js** - Registration validation
- Password strength meter (weak/medium/strong)
- Confirm password matching
- Real-time feedback
- Form submission handling

**CSS Architecture:**
- CSS Variables for theming
- Gradient backgrounds (radial)
- Glassmorphic effects
- Mobile-first responsive design
- Bootstrap 5.3 override styles

---

## Data Flow

### User Registration Flow

```
┌────────────┐
│   Browser  │
└─────┬──────┘
      │ POST /register
      │ {email, password}
      ↓
┌─────────────────┐
│   Flask App     │
│  (app.py)       │
└────┬────────────┘
     │ register_user()
     ↓
┌────────────────────┐
│  AuthService       │
│  (auth_service.py) │
└────┬───────────────┘
     │ sign_up API call
     ↓
┌────────────────┐
│  AWS Cognito   │
│  User Pool     │
└────┬───────────┘
     │ User created
     │ (may require email confirmation)
     ↓
   Success
```

### User Login Flow

```
┌────────────┐
│   Browser  │
└─────┬──────┘
      │ POST /login
      │ {email, password}
      ↓
┌─────────────────┐
│   Flask App     │
│  (app.py)       │
└────┬────────────┘
     │ authenticate_user()
     ↓
┌────────────────────┐
│  AuthService       │
│  (auth_service.py) │
└────┬───────────────┘
     │ initiate_auth API call
     │ (USER_PASSWORD_AUTH flow)
     ↓
┌────────────────┐
│  AWS Cognito   │
└────┬───────────┘
     │ Returns: IdToken, AccessToken, RefreshToken
     ↓
┌─────────────────┐
│   Flask App     │
│  - Decode IdToken (extract user_id)
│  - Store in session
│  - Create Flask-Login session
│  - Redirect to dashboard
└─────────────────┘
```

### File Upload Flow

```
┌────────────┐
│   Browser  │
│  (drag-drop or click)
└─────┬──────┘
      │ File selected
      ↓
┌─────────────────┐
│  app.js         │
│  - Show filename
│  - On submit:
│    XHR POST /upload
│    with file data
└────┬────────────┘
     │
     ↓
┌─────────────────┐
│   Flask App     │
│  - Validate size
│  - Secure filename
│  - Generate UUID key
└────┬────────────┘
     │
     ├→ S3Service.upload_fileobj()
     │  ├→ Calculate file size
     │  └→ Upload to S3 bucket
     │
     └→ models.add_file_metadata()
        └→ Insert into SQLite
     
     ↓
   Success JSON response
     ↓
┌────────────┐
│   Browser  │
│  - Hide progress bar
│  - Reload dashboard or update table
└────────────┘
```

### File Download Flow

```
┌────────────┐
│   Browser  │
└─────┬──────┘
      │ Click download icon
      │ GET /download/{file_id}
      ↓
┌─────────────────┐
│   Flask App     │
│  - Check ownership
│  - Get file metadata from DB
└────┬────────────┘
     │
     └→ S3Service.generate_download_url(s3_key)
        └→ Create presigned URL (5 min expiry)
     
     ↓
   Redirect to presigned URL
     ↓
┌────────────┐
│   Browser  │
│  - Downloads directly from S3
│  - No data passes through Flask
└────────────┘
```

### File Share Flow

```
┌────────────┐
│   Browser  │
└─────┬──────┘
      │ Click share icon
      │ POST /share/{file_id}
      │ {expires_in: 3600}
      ↓
┌─────────────────┐
│   Flask App     │
│  - Validate ownership
│  - Get s3_key
└────┬────────────┘
     │
     └→ S3Service.generate_share_url(s3_key, expires_in)
        └→ Create presigned URL (1-24 hours)
     
     ↓
   JSON response with share_url
     ↓
┌────────────┐
│   Browser  │
│  - Display share URL in modal/popup
│  - User can copy and share
└────────────┘
```

### File Delete Flow

```
┌────────────┐
│   Browser  │
└─────┬──────┘
      │ Click delete icon
      │ POST /delete/{file_id}
      ↓
┌─────────────────┐
│   Flask App     │
│  - Check ownership
│  - Get s3_key
└────┬────────────┘
     │
     ├→ S3Service.delete_file(s3_key)
     │  └→ Delete from S3
     │
     └→ models.delete_file_by_id(file_id)
        └→ Delete from SQLite
     
     ↓
   Redirect to dashboard
     ↓
┌────────────┐
│   Browser  │
│  - File removed from list
└────────────┘
```

---

## Security Model

### Authentication Security

1. **AWS Cognito Integration:**
   - Industry-standard OAuth2/OpenID Connect
   - Managed user pool
   - Password policy enforcement
   - Optional MFA support
   - Account confirmation via email

2. **Session Management:**
   - Flask-Login for session handling
   - Session cookies (HttpOnly recommended for production)
   - 8-hour session lifetime
   - Server-side session storage

3. **Token Security:**
   - JWT IdToken for user identification
   - AccessToken for AWS API calls (if needed)
   - Tokens stored in server-side session (not localStorage)
   - No password storage in application

### File Access Security

1. **User Isolation:**
   - Files stored with user ID prefix: `{user_id}/{uuid}_{filename}`
   - Ownership verification on every operation
   - No cross-user access permitted

2. **Private S3 Bucket:**
   - Block all public access
   - No anonymous access
   - All access via presigned URLs

3. **Presigned URL Security:**
   - Download URLs: 5 minutes expiry
   - Share URLs: 1-24 hours expiry (configurable)
   - URLs are one-time use (single file access)
   - Automatically expire

4. **Input Validation:**
   - Filename sanitization (werkzeug.secure_filename)
   - File size limits (25MB default)
   - MIME type validation
   - Extension whitelisting (optional enhancement)

### Environment Security

1. **Credentials Management:**
   - AWS credentials in .env file (development)
   - Environment variables (production)
   - Never committed to version control
   - Use AWS Secrets Manager (production enhancement)

2. **Flask Secret Key:**
   - Random secret for session encryption
   - Never use default or weak keys
   - Rotate regularly in production

3. **HTTPS in Production:**
   - SESSION_COOKIE_SECURE=true
   - SSL/TLS termination at load balancer or Nginx
   - HSTS headers recommended

---

## API Reference

### Public Endpoints (No Authentication Required)

#### `GET /`
Redirect to login or dashboard based on authentication status.

#### `GET /register`
Display registration form.

#### `POST /register`
Register new user account.

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "SecurePass123!"
}
```

**Response:**
- Success: Redirect to `/login` with success message
- Error: Redirect to `/register` with error message

#### `GET /login`
Display login form.

#### `POST /login`
Authenticate user and create session.

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "SecurePass123!"
}
```

**Response:**
- Success: Redirect to `/dashboard`
- Error: Redirect to `/login` with error message

### Protected Endpoints (Authentication Required)

#### `GET /dashboard`
Display user's file dashboard.

**Response:** HTML page with:
- File list table
- Upload zone
- Storage usage indicator
- Search functionality

#### `POST /upload`
Upload file to S3 and create metadata record.

**Request:** Multipart form data with file

**Response:**
```json
{
  "ok": true,
  "message": "File uploaded.",
  "file_id": 123
}
```

**Error Response:**
```json
{
  "ok": false,
  "message": "Error description"
}
```

#### `GET /download/<int:file_id>`
Generate presigned download URL and redirect.

**Response:** 302 redirect to S3 presigned URL

**Error:** Redirect to dashboard with error flash message

#### `POST /delete/<int:file_id>`
Delete file from S3 and database.

**Response:** Redirect to dashboard with success/error message

#### `POST /share/<int:file_id>`
Generate shareable presigned URL.

**Request Body:**
```json
{
  "expires_in": 3600  // seconds, max 86400 (24 hours)
}
```

**Response:**
```json
{
  "ok": true,
  "share_url": "https://bucket.s3.amazonaws.com/key?...",
  "expires_in": 3600
}
```

#### `GET /logout`
Logout user and clear session.

**Response:** Redirect to `/login`

---

## Database Schema

### Table: `files`

```sql
CREATE TABLE files (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    owner_id TEXT NOT NULL,
    filename TEXT NOT NULL,
    s3_key TEXT NOT NULL UNIQUE,
    file_size INTEGER NOT NULL,
    uploaded_at TEXT NOT NULL
);
```

**Column Descriptions:**

| Column       | Type    | Description                                  |
|--------------|---------|----------------------------------------------|
| id           | INTEGER | Primary key, auto-increment                  |
| owner_id     | TEXT    | Cognito user ID (sub from JWT)               |
| filename     | TEXT    | Original filename (user-provided)            |
| s3_key       | TEXT    | S3 object key (unique identifier)            |
| file_size    | INTEGER | File size in bytes                           |
| uploaded_at  | TEXT    | UTC timestamp (YYYY-MM-DD HH:MM:SS UTC)      |

**Indexes (recommended for production):**
```sql
CREATE INDEX idx_owner_id ON files(owner_id);
CREATE INDEX idx_uploaded_at ON files(uploaded_at DESC);
```

---

## Deployment Options

### 1. Local Development

**Pros:**
- Easy debugging
- Fast iteration
- No infrastructure costs

**Cons:**
- Not accessible externally
- No HTTPS by default
- Single-threaded (development server)

**Setup:**
```bash
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
python app.py
```

### 2. Docker Container

**Pros:**
- Consistent environment
- Easy deployment
- Portable

**Cons:**
- Requires Docker installation
- Slightly more complex

**Setup:**
```bash
docker-compose up -d
```

### 3. AWS EC2

**Pros:**
- Full control
- Scalable
- Custom configuration

**Cons:**
- Requires server management
- Manual security updates

**Recommended Instance:** t2.micro (free tier) or t2.small

### 4. AWS Elastic Beanstalk

**Pros:**
- Managed platform
- Auto-scaling
- Load balancing
- Easy deployment

**Cons:**
- Higher cost than EC2
- Less control

**Setup:**
```bash
eb init
eb create
eb deploy
```

### 5. Heroku

**Pros:**
- Very easy deployment
- Free tier available
- Git-based deployment

**Cons:**
- Ephemeral filesystem (need external DB in production)
- Limited free hours

**Setup:**
```bash
heroku create
git push heroku main
```

### 6. AWS Lambda + API Gateway (Serverless)

**Pros:**
- Pay per request
- Auto-scaling
- No server management

**Cons:**
- More complex architecture
- Cold starts
- Requires Zappa or similar framework

---

## Future Enhancements

### High Priority:
1. **Folder organization** - Create folder structure for files
2. **File preview** - Preview images, PDFs in browser
3. **Batch operations** - Select multiple files for delete/download
4. **User settings** - Profile page, change password
5. **Search improvements** - Filter by date, size, type

### Medium Priority:
6. **File versioning** - Keep file history
7. **Sharing permissions** - Read-only, download-only options
8. **Activity log** - Track all file operations
9. **Email notifications** - Upload confirmations, share notifications
10. **File comments** - Add notes to files

### Low Priority:
11. **Trash/Recycle bin** - Soft delete with recovery
12. **File encryption** - Client-side or server-side encryption
13. **Team workspaces** - Shared folders for teams
14. **Admin dashboard** - User management, analytics
15. **Mobile app** - Native iOS/Android apps

---

## Performance Considerations

### Current Limitations:
- SQLite: Good for <100k files, single instance
- Single server: No horizontal scaling
- No caching layer
- No CDN for static assets

### Optimization Recommendations:

1. **For 1k-10k users:**
   - PostgreSQL or MySQL instead of SQLite
   - Redis session store
   - CloudFront CDN for static assets

2. **For 10k+ users:**
   - RDS (managed database)
   - ElastiCache (Redis/Memcached)
   - Application Load Balancer
   - Auto Scaling Group
   - S3 Transfer Acceleration

3. **Database optimization:**
   - Add indexes on owner_id, uploaded_at
   - Implement pagination (currently all files loaded)
   - Archive old records

4. **File upload optimization:**
   - Direct S3 upload (browser → S3, skip Flask)
   - Multipart upload for large files
   - Resumable uploads

---

## Monitoring & Observability

### Production Checklist:

1. **Logging:**
   - Application logs (Flask)
   - S3 access logs
   - Cognito authentication logs
   - CloudWatch integration

2. **Metrics:**
   - Request rate
   - Error rate
   - Upload/download volumes
   - Storage usage
   - User registrations

3. **Alerting:**
   - Error threshold alerts
   - Storage quota alerts
   - Unusual activity detection

4. **Health Checks:**
   - `/health` endpoint (add to app.py)
   - Database connectivity
   - S3 access verification
   - Cognito availability

---

## Conclusion

This project provides a complete, production-ready cloud file storage solution with:

✅ **Secure authentication** (AWS Cognito)  
✅ **Reliable storage** (AWS S3)  
✅ **Modern UI/UX** (Bootstrap 5 + Custom CSS)  
✅ **Mobile responsive** design  
✅ **Docker support** for easy deployment  
✅ **Comprehensive documentation**  

**Total Lines of Code:** ~2,500 lines (excluding comments and blank lines)

**Estimated Development Time:** 40-60 hours for a single developer

**Ready to deploy:** Yes, with proper AWS configuration

---

For questions, issues, or contributions, refer to:
- README.md for general documentation
- SETUP_GUIDE.md for step-by-step setup
- test_aws.py for connectivity testing
