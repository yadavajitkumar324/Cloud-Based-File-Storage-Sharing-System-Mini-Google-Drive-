# Quick Setup Guide for MiniDrive

This guide walks you through setting up MiniDrive step-by-step.

## Step 1: AWS Account Setup

### Create AWS Account (if you don't have one)
1. Go to [aws.amazon.com](https://aws.amazon.com)
2. Click "Create an AWS Account"
3. Follow the registration process
4. Complete payment verification (free tier available)

## Step 2: Create S3 Bucket

### Visual Steps:

1. **Login to AWS Console** → Navigate to S3 service
   - URL: https://console.aws.amazon.com/s3/

2. **Create Bucket:**
   ```
   Click: [Create bucket]
   
   Bucket name: minidrive-storage-yourname
   AWS Region: us-east-1 (or your preferred region)
   
   Block Public Access settings:
   ☑ Block all public access (keep checked)
   
   Bucket Versioning: (Optional)
   ☐ Enable
   
   Click: [Create bucket]
   ```

3. **Save Your Bucket Name:**
   ```
   Bucket Name: minidrive-storage-yourname
   Region: us-east-1
   ```

## Step 3: Create IAM User for S3 Access

### Visual Steps:

1. **Go to IAM Console:**
   - URL: https://console.aws.amazon.com/iam/

2. **Create User:**
   ```
   Click: Users → [Add users]
   
   Step 1 - User details:
   User name: minidrive-s3-user
   
   Step 2 - Set permissions:
   ☑ Attach policies directly
   Search: "AmazonS3FullAccess"
   ☑ Check the policy
   
   Step 3 - Review and create:
   Click: [Create user]
   ```

3. **Create Access Keys:**
   ```
   Click on: minidrive-s3-user
   Click: [Security credentials] tab
   Scroll to: Access keys
   Click: [Create access key]
   
   Use case: ☑ Application running outside AWS
   Click: [Next] → [Create access key]
   
   ⚠️ IMPORTANT: Copy and save these immediately!
   Access key ID: AKIAXXXXXXXXXXXXXXXX
   Secret access key: xxxxxxxxxxxxxxxxxxxxxxxxxxxxx
   
   Click: [Download .csv file] (backup)
   ```

## Step 4: Create Cognito User Pool

### Visual Steps:

1. **Go to Cognito Console:**
   - URL: https://console.aws.amazon.com/cognito/

2. **Create User Pool:**
   ```
   Click: [Create user pool]
   
   ═══════════════════════════════════════════════
   Step 1: Configure sign-in experience
   ═══════════════════════════════════════════════
   Provider types:
   ☑ Cognito user pool
   
   Cognito user pool sign-in options:
   ☑ Email
   ☐ Username
   ☐ Phone number
   
   Click: [Next]
   
   ═══════════════════════════════════════════════
   Step 2: Configure security requirements
   ═══════════════════════════════════════════════
   Password policy:
   ☑ Cognito defaults (or customize as needed)
   
   Multi-factor authentication:
   ☑ No MFA (for development)
   
   Click: [Next]
   
   ═══════════════════════════════════════════════
   Step 3: Configure sign-up experience
   ═══════════════════════════════════════════════
   Self-service sign-up:
   ☑ Enable self-registration
   
   Required attributes:
   ☑ email
   
   Click: [Next]
   
   ═══════════════════════════════════════════════
   Step 4: Configure message delivery
   ═══════════════════════════════════════════════
   Email provider:
   ☑ Send email with Cognito (for testing)
   
   Note: For production, use Amazon SES
   
   Click: [Next]
   
   ═══════════════════════════════════════════════
   Step 5: Integrate your app
   ═══════════════════════════════════════════════
   User pool name: minidrive-users
   
   Initial app client:
   App client name: minidrive-client
   ☑ Generate a client secret (IMPORTANT!)
   
   Click: [Next]
   
   ═══════════════════════════════════════════════
   Step 6: Review and create
   ═══════════════════════════════════════════════
   Review all settings
   Click: [Create user pool]
   ```

3. **Get User Pool ID:**
   ```
   After creation:
   User pool overview page shows:
   
   User pool ID: us-east-1_ABC123XYZ
   
   ⚠️ Save this value!
   ```

4. **Get App Client Details:**
   ```
   Click: [App integration] tab (top navigation)
   Scroll down to: App clients and analytics
   Click on: minidrive-client
   
   You'll see:
   Client ID: 1a2b3c4d5e6f7g8h9i0j
   
   Click: [Show client secret]
   Client secret: xxxxxxxxxxxxxxxxxxxxxxxxxxxxx
   
   ⚠️ Save both values!
   ```

5. **Enable USER_PASSWORD_AUTH:**
   ```
   Still in App client page:
   Click: [Edit] (in Authentication flows section)
   
   Authentication flows configuration:
   ☑ ALLOW_USER_PASSWORD_AUTH (MUST BE CHECKED!)
   ☑ ALLOW_REFRESH_TOKEN_AUTH
   
   Click: [Save changes]
   ```

## Step 5: Configure Application

1. **Copy environment template:**
   ```bash
   cp .env.example .env
   ```

2. **Edit .env file with your values:**
   ```env
   # Generate a random secret key
   SECRET_KEY=xj8K2m9Pq3nR7wL5vT1bN6cY4eF0gH2i
   
   # AWS Configuration
   AWS_REGION=us-east-1
   AWS_ACCESS_KEY_ID=AKIAXXXXXXXXXXXXXXXX
   AWS_SECRET_ACCESS_KEY=your-secret-access-key-here
   
   # S3 Configuration
   S3_BUCKET_NAME=minidrive-storage-yourname
   
   # Cognito Configuration
   COGNITO_USER_POOL_ID=us-east-1_ABC123XYZ
   COGNITO_APP_CLIENT_ID=1a2b3c4d5e6f7g8h9i0j
   COGNITO_APP_CLIENT_SECRET=your-client-secret-here
   
   # Application Configuration
   DATABASE_PATH=database/app.db
   MAX_FILE_SIZE_MB=25
   USER_STORAGE_LIMIT_MB=200
   SESSION_COOKIE_SECURE=false
   ```

3. **Generate a strong SECRET_KEY:**
   ```bash
   python -c "import secrets; print(secrets.token_hex(32))"
   ```

## Step 6: Run the Application

### Option A: Local Development

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run the application
python app.py

# Access at: http://localhost:5000
```

### Option B: Docker

```bash
# Build and run with Docker Compose
docker-compose up -d

# View logs
docker-compose logs -f

# Access at: http://localhost:5000
```

## Step 7: Test the Application

1. **Register Account:**
   - Go to: http://localhost:5000/register
   - Enter email: test@example.com
   - Enter password: TestPass123!
   - Click "Create Account"
   - If email verification is enabled, check your email

2. **Confirm Email (if required):**
   - Check email inbox for verification code
   - Or disable verification in Cognito settings for testing

3. **Login:**
   - Go to: http://localhost:5000/login
   - Enter your credentials
   - Click "Sign In"

4. **Upload File:**
   - Drag and drop a file, or click "Choose File"
   - Wait for upload to complete
   - File appears in dashboard

5. **Verify in AWS Console:**
   - Go to S3 console
   - Open your bucket
   - You should see file uploaded under: `{user-id}/{uuid}_{filename}`

6. **Test Download:**
   - Click download icon next to file
   - File should download successfully

7. **Test Share:**
   - Click share icon
   - Copy the generated link
   - Open in incognito/private window
   - File should be accessible via the presigned URL

8. **Test Delete:**
   - Click trash icon
   - Confirm deletion
   - File removed from dashboard and S3

## Common Setup Issues

### Issue 1: "NotAuthorizedException: Unable to verify secret hash for client"

**Cause:** App client secret is incorrect or missing

**Solution:**
1. Go to Cognito console → Your user pool → App integration → App clients
2. Click on your client
3. Copy the client secret exactly
4. Update `COGNITO_APP_CLIENT_SECRET` in .env

### Issue 2: "InvalidParameterException: USER_PASSWORD_AUTH flow not enabled"

**Cause:** Authentication flow not enabled in Cognito

**Solution:**
1. Go to Cognito console → Your user pool → App integration → App clients
2. Click your app client → Edit
3. Under "Authentication flows configuration"
4. Check ☑ `ALLOW_USER_PASSWORD_AUTH`
5. Save changes

### Issue 3: "AccessDenied: Access Denied" for S3

**Cause:** IAM user doesn't have S3 permissions

**Solution:**
1. Go to IAM console → Users → minidrive-s3-user
2. Click "Add permissions" → "Attach policies"
3. Search and attach: `AmazonS3FullAccess`
4. Or create custom policy with PutObject, GetObject, DeleteObject, ListBucket

### Issue 4: "NoSuchBucket: The specified bucket does not exist"

**Cause:** Bucket name mismatch or bucket in different region

**Solution:**
1. Verify bucket name in S3 console
2. Verify region matches between .env and bucket location
3. Update `S3_BUCKET_NAME` and `AWS_REGION` in .env

### Issue 5: "User does not exist" or "Invalid credentials"

**Cause:** User not confirmed in Cognito

**Solution:**
1. Go to Cognito console → Your user pool → Users
2. Find your user
3. If status is "FORCE_CHANGE_PASSWORD" or "UNCONFIRMED":
   - For dev: Manually confirm user in console
   - Click user → Actions → Confirm account
4. Try logging in again

### Issue 6: Database connection errors

**Cause:** Database directory doesn't exist

**Solution:**
```bash
mkdir -p database
python -c "from database.models import init_db; init_db('database/app.db')"
```

### Issue 7: "ImportError: No module named 'boto3'"

**Cause:** Dependencies not installed

**Solution:**
```bash
pip install -r requirements.txt
```

## Quick Test Script

Create `test_aws.py` to verify AWS connectivity:

```python
import boto3
import os
from dotenv import load_dotenv

load_dotenv()

# Test S3
try:
    s3 = boto3.client(
        's3',
        region_name=os.getenv('AWS_REGION'),
        aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID'),
        aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY')
    )
    s3.head_bucket(Bucket=os.getenv('S3_BUCKET_NAME'))
    print("✅ S3 connection successful!")
except Exception as e:
    print(f"❌ S3 connection failed: {e}")

# Test Cognito
try:
    cognito = boto3.client(
        'cognito-idp',
        region_name=os.getenv('AWS_REGION'),
        aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID'),
        aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY')
    )
    cognito.describe_user_pool(UserPoolId=os.getenv('COGNITO_USER_POOL_ID'))
    print("✅ Cognito connection successful!")
except Exception as e:
    print(f"❌ Cognito connection failed: {e}")
```

Run with: `python test_aws.py`

## Next Steps After Setup

1. **Customize branding:**
   - Update logos and colors in templates
   - Modify brand name in sidebar

2. **Add features:**
   - Folder organization
   - File preview
   - Batch operations
   - Sharing permissions

3. **Enhance security:**
   - Enable Cognito MFA
   - Set up AWS WAF
   - Configure CloudFront CDN

4. **Monitor usage:**
   - Set up CloudWatch alarms
   - Monitor S3 storage costs
   - Track active users

5. **Deploy to production:**
   - Set up domain name
   - Configure SSL/TLS
   - Use production email service (SES)
   - Enable session security

---

**Need Help?** Check the main README.md or AWS documentation.
