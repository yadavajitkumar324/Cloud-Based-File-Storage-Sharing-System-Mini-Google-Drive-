# MiniDrive - Cloud File Storage & Sharing Application

A complete cloud-based file storage and sharing web application similar to Google Drive, built with Flask, AWS S3, and AWS Cognito.

## Features

✅ **User Authentication** - Secure authentication using AWS Cognito  
✅ **File Upload** - Upload files directly to AWS S3 with progress tracking  
✅ **File Management** - View, download, and delete your files  
✅ **File Sharing** - Generate temporary shareable links with presigned URLs  
✅ **Modern UI** - Responsive dashboard with drag-and-drop upload  
✅ **Storage Tracking** - Monitor storage usage with visual indicators  
✅ **File Type Icons** - Automatic icon detection based on file type  
✅ **Search Functionality** - Live search through your files  
✅ **Mobile Responsive** - Works seamlessly on all devices  
✅ **Docker Support** - Easy deployment with Docker containerization  

## Tech Stack

- **Backend:** Python Flask 3.x
- **Frontend:** HTML5, CSS3, JavaScript (Vanilla), Bootstrap 5.3
- **Cloud Storage:** AWS S3
- **Authentication:** AWS Cognito
- **Database:** SQLite (file metadata)
- **Deployment:** Docker & Docker Compose

## Project Structure

```
miniGoogDrive/
│
├── app.py                      # Main Flask application
├── config.py                   # Configuration management
├── requirements.txt            # Python dependencies
├── Dockerfile                  # Docker container configuration
├── docker-compose.yml          # Docker Compose setup
├── .env.example               # Environment variables template
├── README.md                   # This file
│
├── static/                     # Static assets
│   ├── css/
│   │   └── style.css          # Application styles
│   └── js/
│       ├── app.js             # Dashboard functionality
│       ├── login.js           # Login validation
│       └── register.js        # Register validation
│
├── templates/                  # HTML templates
│   ├── login.html             # Login page
│   ├── register.html          # Registration page
│   └── dashboard.html         # Main dashboard
│
├── services/                   # Business logic services
│   ├── s3_service.py          # AWS S3 operations
│   └── auth_service.py        # AWS Cognito authentication
│
└── database/                   # Database layer
    └── models.py              # SQLite models and queries
```

## Prerequisites

Before you begin, ensure you have:

- Python 3.8 or higher
- AWS Account with appropriate permissions
- Docker (optional, for containerized deployment)

## AWS Setup

### 1. Configure AWS S3

1. **Create an S3 Bucket:**
   - Go to [AWS S3 Console](https://console.aws.amazon.com/s3/)
   - Click "Create bucket"
   - Choose a unique bucket name (e.g., `minidrive-storage-yourname`)
   - Select your preferred region (e.g., `us-east-1`)
   - **Block Public Access:** Keep all public access blocked (recommended)
   - Enable "Bucket Versioning" (optional but recommended)
   - Click "Create bucket"

2. **Configure CORS (if accessing from different domains):**
   - Go to your bucket → Permissions → CORS
   - Add the following configuration:
   ```json
   [
     {
       "AllowedHeaders": ["*"],
       "AllowedMethods": ["GET", "PUT", "POST", "DELETE"],
       "AllowedOrigins": ["*"],
       "ExposeHeaders": []
     }
   ]
   ```

3. **Create IAM User for S3 Access:**
   - Go to [AWS IAM Console](https://console.aws.amazon.com/iam/)
   - Click "Users" → "Add users"
   - Username: `minidrive-s3-user`
   - Select "Access key - Programmatic access"
   - Attach policy: `AmazonS3FullAccess` (or create a custom policy for your bucket)
   - **Save the Access Key ID and Secret Access Key** (you'll need these)

### 2. Configure AWS Cognito

1. **Create a Cognito User Pool:**
   - Go to [AWS Cognito Console](https://console.aws.amazon.com/cognito/)
   - Click "Create user pool"
   - **Step 1 - Authentication providers:**
     - Sign-in options: Email
     - Provider: Cognito user pool
   - **Step 2 - Security requirements:**
     - Password policy: Choose your requirements (default is fine)
     - MFA: Optional (No MFA is fine for development)
   - **Step 3 - Sign-up experience:**
     - Self-registration: Allow users to sign themselves up
     - Required attributes: email
     - Allow Cognito to automatically send messages to verify and confirm
   - **Step 4 - Message delivery:**
     - Email provider: Send email with Cognito (for testing)
     - For production, configure SES
   - **Step 5 - Integrate your app:**
     - User pool name: `minidrive-users`
     - App client name: `minidrive-client`
     - **IMPORTANT:** Generate a client secret (check the box)
     - Click "Create user pool"

2. **Get Cognito Configuration:**
   - After creation, note down:
     - **User Pool ID** (e.g., `us-east-1_ABC123DEF`)
     - Go to "App integration" tab → "App clients"
     - Click on your app client
     - **App Client ID** (e.g., `7a8b9c0d1e2f3g4h5i6j7k`)
     - **App Client Secret** (click "Show client secret")

3. **Configure App Client Settings:**
   - In your app client settings:
   - **Authentication flows:** Enable `ALLOW_USER_PASSWORD_AUTH`
   - This allows username/password authentication flow
   - Go to "App integration" → "App clients" → Your client → Edit
   - Under "Authentication flows configuration", check `ALLOW_USER_PASSWORD_AUTH`
   - Save changes

## Installation & Setup

### Option 1: Local Development

1. **Clone the repository:**
   ```bash
   git clone <your-repo-url>
   cd miniGoogDrive
   ```

2. **Create virtual environment:**
   ```bash
   python -m venv venv
   
   # On Windows:
   venv\Scripts\activate
   
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables:**
   ```bash
   # Copy the example file
   cp .env.example .env
   
   # Edit .env with your actual AWS credentials and Cognito details
   ```

5. **Update your `.env` file with actual values:**
   ```env
   SECRET_KEY=your-random-secret-key-here
   
   AWS_REGION=us-east-1
   AWS_ACCESS_KEY_ID=AKIAXXXXXXXXXXXXXXXX
   AWS_SECRET_ACCESS_KEY=your-secret-access-key-here
   
   S3_BUCKET_NAME=your-bucket-name
   
   COGNITO_USER_POOL_ID=us-east-1_XXXXXXXXX
   COGNITO_APP_CLIENT_ID=your-app-client-id
   COGNITO_APP_CLIENT_SECRET=your-app-client-secret
   
   DATABASE_PATH=database/app.db
   MAX_FILE_SIZE_MB=25
   USER_STORAGE_LIMIT_MB=200
   ```

6. **Run the application:**
   ```bash
   python app.py
   ```

7. **Access the application:**
   - Open your browser and navigate to: `http://localhost:5000`

### Option 2: Docker Deployment

1. **Configure environment variables:**
   ```bash
   cp .env.example .env
   # Edit .env with your AWS credentials
   ```

2. **Build and run with Docker Compose:**
   ```bash
   docker-compose up -d
   ```

3. **Access the application:**
   - Open your browser and navigate to: `http://localhost:5000`

4. **View logs:**
   ```bash
   docker-compose logs -f
   ```

5. **Stop the application:**
   ```bash
   docker-compose down
   ```

### Option 3: Docker without Compose

1. **Build the Docker image:**
   ```bash
   docker build -t minidrive .
   ```

2. **Run the container:**
   ```bash
   docker run -d \
     -p 5000:5000 \
     --env-file .env \
     -v $(pwd)/database:/app/database \
     --name minidrive-app \
     minidrive
   ```

## Usage Guide

### 1. Register a New Account
- Navigate to `/register`
- Enter your email and password
- Click "Create Account"
- If email verification is enabled in Cognito, check your email and confirm your account

### 2. Login
- Navigate to `/login`
- Enter your registered email and password
- Click "Sign In"

### 3. Upload Files
- **Method 1:** Drag and drop files onto the upload zone
- **Method 2:** Click "Choose File" button to browse and select
- Upload progress is shown in real-time
- Files are immediately visible in your file list

### 4. Manage Files
- **Download:** Click the download icon next to any file
- **Delete:** Click the trash icon to remove a file
- **Share:** Click the share icon to generate a temporary shareable link
- **Search:** Use the search box to filter files by name

### 5. Monitor Storage
- View your storage usage in the sidebar
- Shows percentage of total allocated storage

## Security Considerations

### Production Deployment Checklist:

- [ ] Use strong, randomly generated `SECRET_KEY`
- [ ] Enable `SESSION_COOKIE_SECURE=true` (requires HTTPS)
- [ ] Configure proper S3 bucket policies (restrict public access)
- [ ] Use IAM roles with minimal required permissions
- [ ] Enable MFA on your AWS account
- [ ] Set up CloudWatch logging for monitoring
- [ ] Enable Cognito MFA for user accounts
- [ ] Configure proper CORS policies
- [ ] Use AWS Secrets Manager instead of .env for credentials
- [ ] Set up rate limiting (e.g., Flask-Limiter)
- [ ] Enable HTTPS with SSL certificates
- [ ] Configure backup strategy for database

## AWS Cognito Configuration Details

### User Pool Settings:

**Required Attributes:**
- Email (used as username)

**Password Policy:**
- Minimum length: 8 characters
- Require numbers, special characters, uppercase, lowercase (recommended)

**Authentication Flows:**
- `ALLOW_USER_PASSWORD_AUTH` - Must be enabled for this application

**App Client Settings:**
- Generate client secret: Yes (required)
- Authentication flows: Enable `USER_PASSWORD_AUTH`

### Common Cognito Issues:

**Issue:** "USER_PASSWORD_AUTH flow not enabled"
- **Solution:** Go to your App Client → Edit → Enable `ALLOW_USER_PASSWORD_AUTH` flow

**Issue:** "NotAuthorizedException: Incorrect username or password"
- **Solution:** Ensure email is confirmed if verification is required

**Issue:** "InvalidParameterException: Missing required parameter SECRET_HASH"
- **Solution:** Ensure `COGNITO_APP_CLIENT_SECRET` is set in .env

## AWS S3 Configuration Details

### Bucket Policy Example (Optional):

For additional security, you can add a bucket policy that restricts access:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "AllowAuthenticatedAccess",
      "Effect": "Allow",
      "Principal": {
        "AWS": "arn:aws:iam::YOUR-ACCOUNT-ID:user/minidrive-s3-user"
      },
      "Action": [
        "s3:GetObject",
        "s3:PutObject",
        "s3:DeleteObject"
      ],
      "Resource": "arn:aws:s3:::your-bucket-name/*"
    }
  ]
}
```

### IAM Policy for S3 User:

Create a custom policy with minimal permissions:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "s3:PutObject",
        "s3:GetObject",
        "s3:DeleteObject",
        "s3:ListBucket"
      ],
      "Resource": [
        "arn:aws:s3:::your-bucket-name",
        "arn:aws:s3:::your-bucket-name/*"
      ]
    }
  ]
}
```

## Troubleshooting

### Database Initialization Issues:
```bash
# Delete and recreate database
rm database/app.db
python -c "from database.models import init_db; init_db('database/app.db')"
```

### AWS Credentials Issues:
```bash
# Test AWS credentials
python -c "import boto3; print(boto3.client('s3').list_buckets())"
```

### Cognito Connection Issues:
```bash
# Test Cognito connection
python -c "import boto3; print(boto3.client('cognito-idp', region_name='us-east-1').list_user_pools(MaxResults=10))"
```

### Port Already in Use:
```bash
# Change port in app.py or use different port
# app.run(host="0.0.0.0", port=5001, debug=True)
```

## API Endpoints

| Method | Endpoint              | Description                    | Auth Required |
|--------|-----------------------|--------------------------------|---------------|
| GET    | `/`                   | Redirect to login or dashboard | No            |
| GET    | `/register`           | Registration page              | No            |
| POST   | `/register`           | Create new account             | No            |
| GET    | `/login`              | Login page                     | No            |
| POST   | `/login`              | Authenticate user              | No            |
| GET    | `/logout`             | Logout user                    | Yes           |
| GET    | `/dashboard`          | View files dashboard           | Yes           |
| POST   | `/upload`             | Upload file to S3              | Yes           |
| GET    | `/download/<file_id>` | Download file from S3          | Yes           |
| POST   | `/delete/<file_id>`   | Delete file                    | Yes           |
| POST   | `/share/<file_id>`    | Generate shareable link        | Yes           |

## Environment Variables

| Variable                    | Description                              | Example                          |
|-----------------------------|------------------------------------------|----------------------------------|
| SECRET_KEY                  | Flask session secret key                 | `random-secret-key`              |
| AWS_REGION                  | AWS region for services                  | `us-east-1`                      |
| AWS_ACCESS_KEY_ID           | AWS access key                           | `AKIAXXXXXXXXXXXXXXXX`           |
| AWS_SECRET_ACCESS_KEY       | AWS secret key                           | `your-secret-key`                |
| S3_BUCKET_NAME              | S3 bucket name                           | `minidrive-storage`              |
| COGNITO_USER_POOL_ID        | Cognito user pool ID                     | `us-east-1_XXXXXXXXX`            |
| COGNITO_APP_CLIENT_ID       | Cognito app client ID                    | `7a8b9c0d1e2f3g4h5i6j7k`         |
| COGNITO_APP_CLIENT_SECRET   | Cognito app client secret                | `your-client-secret`             |
| DATABASE_PATH               | SQLite database path                     | `database/app.db`                |
| MAX_FILE_SIZE_MB            | Maximum file upload size                 | `25`                             |
| USER_STORAGE_LIMIT_MB       | Per-user storage limit                   | `200`                            |
| SESSION_COOKIE_SECURE       | Use secure cookies (HTTPS only)          | `false` (dev), `true` (prod)     |

## Development

### Running in Debug Mode:

```bash
python app.py
```

The application will run on `http://localhost:5000` with hot-reload enabled.

### Testing File Upload:

1. Register and login
2. Navigate to dashboard
3. Upload a small test file
4. Check AWS S3 console to verify file is uploaded
5. Check SQLite database for metadata entry

### Database Management:

```python
# Initialize database
from database.models import init_db
init_db('database/app.db')

# View all files
import sqlite3
conn = sqlite3.connect('database/app.db')
cursor = conn.execute('SELECT * FROM files')
for row in cursor:
    print(row)
```

## Deployment to Production

### AWS EC2 Deployment:

1. **Launch EC2 Instance:**
   - Amazon Linux 2 or Ubuntu
   - t2.micro or larger
   - Configure security group (allow port 80, 443, 5000)

2. **Install Docker:**
   ```bash
   sudo yum update -y
   sudo yum install docker -y
   sudo service docker start
   sudo usermod -a -G docker ec2-user
   
   # Install Docker Compose
   sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
   sudo chmod +x /usr/local/bin/docker-compose
   ```

3. **Deploy Application:**
   ```bash
   git clone <your-repo>
   cd miniGoogDrive
   cp .env.example .env
   # Edit .env with production values
   docker-compose up -d
   ```

4. **Set up Nginx (optional, recommended):**
   ```bash
   sudo yum install nginx -y
   # Configure Nginx as reverse proxy
   ```

### AWS Elastic Beanstalk Deployment:

1. **Install EB CLI:**
   ```bash
   pip install awsebcli
   ```

2. **Initialize and Deploy:**
   ```bash
   eb init -p python-3.11 minidrive
   eb create minidrive-env
   eb setenv $(cat .env | xargs)
   eb deploy
   ```

### Docker Hub Deployment:

1. **Build and push image:**
   ```bash
   docker build -t yourusername/minidrive:latest .
   docker push yourusername/minidrive:latest
   ```

2. **Pull and run on any server:**
   ```bash
   docker pull yourusername/minidrive:latest
   docker run -d -p 5000:5000 --env-file .env yourusername/minidrive:latest
   ```

## Cost Considerations

### AWS Free Tier:
- **S3:** 5 GB storage, 20,000 GET requests, 2,000 PUT requests
- **Cognito:** 50,000 MAUs (Monthly Active Users)
- **Data Transfer:** 100 GB per month

### Estimated Monthly Costs (beyond free tier):
- **S3 Storage:** ~$0.023 per GB
- **S3 Requests:** ~$0.005 per 1,000 requests
- **Data Transfer:** ~$0.09 per GB (first 10 TB)
- **Cognito:** Free up to 50,000 MAU

## Features Explanation

### File Upload with Progress Tracking:
- Real-time upload progress bar using XMLHttpRequest
- Drag-and-drop support
- File size validation before upload
- Preventing duplicate uploads during upload process

### Presigned URLs for Security:
- Files are never publicly accessible
- Download links expire after 5 minutes
- Share links are temporary (default 1 hour, max 24 hours)
- Each link is unique and time-limited

### Session Management:
- Flask-Login for session handling
- Cognito tokens stored in session
- Automatic logout after 8 hours of inactivity
- Secure session cookies

### File Type Detection:
- Automatic icon assignment based on file extension
- Color-coded by category (images, PDFs, documents, archives, spreadsheets)
- Visual indicators for better UX

## Customization

### Change Storage Limits:
Edit `.env`:
```env
MAX_FILE_SIZE_MB=50
USER_STORAGE_LIMIT_MB=500
```

### Change Session Duration:
Edit `config.py`:
```python
PERMANENT_SESSION_LIFETIME = timedelta(hours=24)
```

### Add File Type Icons:
Edit `static/js/app.js` → `setFileTypeIcons()` function

### Customize UI Colors:
Edit `static/css/style.css` or inline styles in templates

## License

This project is open source and available for educational purposes.

## Support

For issues or questions:
1. Check AWS S3 and Cognito are properly configured
2. Verify environment variables are correctly set
3. Check application logs for error details
4. Ensure IAM permissions are properly configured

## Credits

Built with Flask, AWS S3, AWS Cognito, Bootstrap 5, and ❤️
