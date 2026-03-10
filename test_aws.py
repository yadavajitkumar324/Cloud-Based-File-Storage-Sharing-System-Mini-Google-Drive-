"""
Test script to verify AWS S3 and Cognito connectivity.
Run this before starting the application to ensure everything is configured correctly.
"""

import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


PLACEHOLDER_PREFIXES = (
    "your-",
    "replace-",
    "example",
)


def _is_placeholder(value: str) -> bool:
    if not value:
        return True
    lower = value.strip().lower()
    return any(lower.startswith(prefix) for prefix in PLACEHOLDER_PREFIXES)

def test_environment_variables():
    """Check if all required environment variables are set."""
    print("=" * 60)
    print("Testing Environment Variables")
    print("=" * 60)
    
    required_vars = [
        'SECRET_KEY',
        'AWS_REGION',
        'AWS_ACCESS_KEY_ID',
        'AWS_SECRET_ACCESS_KEY',
        'S3_BUCKET_NAME',
        'COGNITO_USER_POOL_ID',
        'COGNITO_APP_CLIENT_ID',
        'COGNITO_APP_CLIENT_SECRET'
    ]
    
    missing_vars = []
    placeholder_vars = []
    for var in required_vars:
        value = os.getenv(var)
        if not value:
            missing_vars.append(var)
            print(f"❌ {var}: NOT SET")
        else:
            if _is_placeholder(value):
                placeholder_vars.append(var)

            # Mask sensitive values
            if 'SECRET' in var or 'KEY' in var:
                display_value = value[:8] + "..." if len(value) > 8 else "***"
            else:
                display_value = value
            status = "⚠️" if _is_placeholder(value) else "✅"
            suffix = " (placeholder detected)" if _is_placeholder(value) else ""
            print(f"{status} {var}: {display_value}{suffix}")

    # Optional when using temporary credentials.
    session_token = os.getenv('AWS_SESSION_TOKEN', '')
    if session_token:
        print("✅ AWS_SESSION_TOKEN: provided")
    else:
        print("ℹ️ AWS_SESSION_TOKEN: not set (only needed for temporary STS credentials)")

    print(
        f"ℹ️ Effective regions: S3={os.getenv('S3_REGION') or os.getenv('AWS_REGION')}, "
        f"Cognito={os.getenv('COGNITO_REGION') or os.getenv('AWS_REGION')}"
    )
    
    if missing_vars:
        print(f"\n❌ Missing required variables: {', '.join(missing_vars)}")
        print("Please set these in your .env file\n")
        return False

    if placeholder_vars:
        print(f"\n❌ Placeholder values detected: {', '.join(placeholder_vars)}")
        print("Replace 'your-...' values in .env with real AWS/Cognito values.\n")
        return False
    
    print("\n✅ All environment variables are set!\n")
    return True


def test_s3_connection():
    """Test connection to AWS S3."""
    print("=" * 60)
    print("Testing S3 Connection")
    print("=" * 60)
    
    try:
        import boto3
        from botocore.exceptions import ClientError
        
        bucket_name = os.getenv('S3_BUCKET_NAME')
        if _is_placeholder(bucket_name):
            print("❌ S3_BUCKET_NAME still has a placeholder value.")
            print("   Update .env with your real bucket name.")
            return False

        s3_client = boto3.client(
            's3',
            region_name=os.getenv('S3_REGION') or os.getenv('AWS_REGION'),
            aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID'),
            aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY'),
            aws_session_token=os.getenv('AWS_SESSION_TOKEN') or None,
        )
        
        # Test bucket access
        s3_client.head_bucket(Bucket=bucket_name)
        print(f"✅ Successfully connected to S3 bucket: {bucket_name}")
        
        # List objects (just to test permissions)
        response = s3_client.list_objects_v2(Bucket=bucket_name, MaxKeys=1)
        print(f"✅ S3 permissions verified (ListObjects works)")
        
        return True
        
    except ClientError as e:
        error_code = e.response['Error']['Code']
        if error_code == '403':
            print(f"❌ Access Denied to bucket: {bucket_name}")
            print("   Check IAM permissions for your user")
        elif error_code == '404':
            print(f"❌ Bucket not found: {bucket_name}")
            print("   Create the bucket or check the bucket name")
        else:
            print(f"❌ S3 Error: {e}")
        return False
        
    except Exception as e:
        print(f"❌ S3 connection failed: {e}")
        return False


def test_cognito_connection():
    """Test connection to AWS Cognito."""
    print("\n" + "=" * 60)
    print("Testing Cognito Connection")
    print("=" * 60)
    
    try:
        import boto3
        from botocore.exceptions import ClientError
        
        user_pool_id = os.getenv('COGNITO_USER_POOL_ID')
        app_client_id = os.getenv('COGNITO_APP_CLIENT_ID')

        if _is_placeholder(user_pool_id) or _is_placeholder(app_client_id):
            print("❌ Cognito settings still have placeholder values.")
            print("   Update COGNITO_USER_POOL_ID and COGNITO_APP_CLIENT_ID in .env.")
            return False

        cognito_client = boto3.client(
            'cognito-idp',
            region_name=os.getenv('COGNITO_REGION') or os.getenv('AWS_REGION'),
            aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID'),
            aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY'),
            aws_session_token=os.getenv('AWS_SESSION_TOKEN') or None,
        )
        
        # Describe user pool
        response = cognito_client.describe_user_pool(UserPoolId=user_pool_id)
        pool_name = response['UserPool']['Name']
        print(f"✅ Successfully connected to Cognito User Pool: {pool_name}")
        print(f"   Pool ID: {user_pool_id}")
        
        # Check app client
        client_response = cognito_client.describe_user_pool_client(
            UserPoolId=user_pool_id,
            ClientId=app_client_id
        )
        
        explicit_auth_flows = client_response['UserPoolClient'].get('ExplicitAuthFlows', [])
        
        if 'ALLOW_USER_PASSWORD_AUTH' in explicit_auth_flows:
            print(f"✅ USER_PASSWORD_AUTH is enabled")
        else:
            print(f"⚠️  WARNING: USER_PASSWORD_AUTH is NOT enabled!")
            print(f"   Enable it in Cognito console → App clients → Edit → Authentication flows")
            print(f"   Current flows: {explicit_auth_flows}")
        
        return True
        
    except ClientError as e:
        error_code = e.response['Error']['Code']
        if error_code in ('UnrecognizedClientException', 'InvalidClientTokenId', 'ExpiredToken'):
            print("❌ AWS credentials are invalid or expired.")
            print("   If using temporary credentials, set AWS_SESSION_TOKEN in .env as well.")
        print(f"❌ Cognito Error ({error_code}): {e.response['Error']['Message']}")
        return False
        
    except Exception as e:
        print(f"❌ Cognito connection failed: {e}")
        return False


def test_database():
    """Test database initialization."""
    print("\n" + "=" * 60)
    print("Testing Database")
    print("=" * 60)
    
    try:
        from database.models import init_db
        
        db_path = os.getenv('DATABASE_PATH', 'database/app.db')
        init_db(db_path)
        
        print(f"✅ Database initialized successfully at: {db_path}")
        return True
        
    except Exception as e:
        print(f"❌ Database initialization failed: {e}")
        return False


def main():
    """Run all tests."""
    print("\n")
    print("╔" + "=" * 58 + "╗")
    print("║" + " " * 15 + "MiniDrive AWS Setup Test" + " " * 19 + "║")
    print("╚" + "=" * 58 + "╝")
    print()
    
    results = []
    
    # Test environment variables
    results.append(("Environment Variables", test_environment_variables()))
    
    # Test S3 connection
    results.append(("S3 Connection", test_s3_connection()))
    
    # Test Cognito connection
    results.append(("Cognito Connection", test_cognito_connection()))
    
    # Test database
    results.append(("Database", test_database()))
    
    # Summary
    print("\n" + "=" * 60)
    print("Test Summary")
    print("=" * 60)
    
    all_passed = all(result[1] for result in results)
    
    for test_name, passed in results:
        status = "✅ PASSED" if passed else "❌ FAILED"
        print(f"{status}: {test_name}")
    
    print("=" * 60)
    
    if all_passed:
        print("\n🎉 All tests passed! You're ready to run the application.")
        print("Run: python app.py")
        print()
        return 0
    else:
        print("\n⚠️  Some tests failed. Please fix the issues above before running the app.")
        print()
        return 1


if __name__ == "__main__":
    sys.exit(main())
