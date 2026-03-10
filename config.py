import os
from datetime import timedelta
from dotenv import load_dotenv


load_dotenv()


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-change-me")

    AWS_REGION = os.getenv("AWS_REGION", "us-east-1")
    S3_REGION = os.getenv("S3_REGION", AWS_REGION)
    COGNITO_REGION = os.getenv("COGNITO_REGION", AWS_REGION)
    AWS_ACCESS_KEY_ID = os.getenv("AWS_ACCESS_KEY_ID")
    AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY")
    AWS_SESSION_TOKEN = os.getenv("AWS_SESSION_TOKEN")

    S3_BUCKET_NAME = os.getenv("S3_BUCKET_NAME")

    COGNITO_USER_POOL_ID = os.getenv("COGNITO_USER_POOL_ID")
    COGNITO_APP_CLIENT_ID = os.getenv("COGNITO_APP_CLIENT_ID")
    COGNITO_APP_CLIENT_SECRET = os.getenv("COGNITO_APP_CLIENT_SECRET")

    DATABASE_PATH = os.getenv("DATABASE_PATH", "database/app.db")

    MAX_FILE_SIZE_MB = int(os.getenv("MAX_FILE_SIZE_MB", "25"))
    MAX_CONTENT_LENGTH = MAX_FILE_SIZE_MB * 1024 * 1024

    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SECURE = os.getenv("SESSION_COOKIE_SECURE", "false").lower() == "true"
    SESSION_COOKIE_SAMESITE = os.getenv("SESSION_COOKIE_SAMESITE", "Lax")
    PERMANENT_SESSION_LIFETIME = timedelta(hours=8)

    @classmethod
    def validate(cls) -> None:
        required = {
            "AWS_ACCESS_KEY_ID": cls.AWS_ACCESS_KEY_ID,
            "AWS_SECRET_ACCESS_KEY": cls.AWS_SECRET_ACCESS_KEY,
            "S3_BUCKET_NAME": cls.S3_BUCKET_NAME,
            "COGNITO_USER_POOL_ID": cls.COGNITO_USER_POOL_ID,
            "COGNITO_APP_CLIENT_ID": cls.COGNITO_APP_CLIENT_ID,
            "COGNITO_APP_CLIENT_SECRET": cls.COGNITO_APP_CLIENT_SECRET,
        }

        missing = [name for name, value in required.items() if not value or not str(value).strip()]

        # Catch untouched template values from .env.example to avoid opaque AWS SDK errors.
        placeholders = [
            name
            for name, value in required.items()
            if isinstance(value, str) and value.strip().lower().startswith("your-")
        ]

        if missing or placeholders:
            issues = []
            if missing:
                issues.append(f"missing: {', '.join(missing)}")
            if placeholders:
                issues.append(f"placeholder values: {', '.join(placeholders)}")
            raise RuntimeError(
                "Invalid configuration in .env. "
                + "; ".join(issues)
                + ". Update .env with real AWS/Cognito values."
            )
