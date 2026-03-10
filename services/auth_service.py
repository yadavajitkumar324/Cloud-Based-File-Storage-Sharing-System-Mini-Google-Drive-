import base64
import hashlib
import hmac
from typing import Dict

import boto3
from botocore.exceptions import ClientError


class AuthService:
    def __init__(
        self,
        region: str,
        app_client_id: str,
        app_client_secret: str = None,
        aws_access_key_id: str = None,
        aws_secret_access_key: str = None,
        aws_session_token: str = None,
    ):
        if not app_client_id:
            raise ValueError("COGNITO_APP_CLIENT_ID is required")

        self.app_client_id = app_client_id
        self.app_client_secret = app_client_secret
        self.client = boto3.client(
            "cognito-idp",
            region_name=region,
            aws_access_key_id=aws_access_key_id,
            aws_secret_access_key=aws_secret_access_key,
            aws_session_token=aws_session_token,
        )

    def _secret_hash(self, username: str) -> str:
        if not self.app_client_secret:
            return ""

        message = username + self.app_client_id
        digest = hmac.new(
            self.app_client_secret.encode("utf-8"),
            message.encode("utf-8"),
            hashlib.sha256,
        ).digest()
        return base64.b64encode(digest).decode()

    def register_user(self, email: str, password: str) -> Dict:
        payload = {
            "ClientId": self.app_client_id,
            "Username": email,
            "Password": password,
            "UserAttributes": [{"Name": "email", "Value": email}],
        }

        if self.app_client_secret:
            payload["SecretHash"] = self._secret_hash(email)

        try:
            return self.client.sign_up(**payload)
        except ClientError as exc:
            raise RuntimeError(exc.response["Error"].get("Message", "Unable to register user")) from exc

    def authenticate_user(self, email: str, password: str) -> Dict:
        auth_params = {
            "USERNAME": email,
            "PASSWORD": password,
        }

        if self.app_client_secret:
            auth_params["SECRET_HASH"] = self._secret_hash(email)

        try:
            response = self.client.initiate_auth(
                ClientId=self.app_client_id,
                AuthFlow="USER_PASSWORD_AUTH",
                AuthParameters=auth_params,
            )
            return response["AuthenticationResult"]
        except ClientError as exc:
            raise RuntimeError(exc.response["Error"].get("Message", "Invalid credentials")) from exc

    def confirm_user(self, email: str, code: str) -> Dict:
        payload = {
            "ClientId": self.app_client_id,
            "Username": email,
            "ConfirmationCode": code,
        }

        if self.app_client_secret:
            payload["SecretHash"] = self._secret_hash(email)

        try:
            return self.client.confirm_sign_up(**payload)
        except ClientError as exc:
            raise RuntimeError(exc.response["Error"].get("Message", "Unable to confirm account")) from exc

    def resend_confirmation_code(self, email: str) -> Dict:
        payload = {
            "ClientId": self.app_client_id,
            "Username": email,
        }

        if self.app_client_secret:
            payload["SecretHash"] = self._secret_hash(email)

        try:
            return self.client.resend_confirmation_code(**payload)
        except ClientError as exc:
            raise RuntimeError(exc.response["Error"].get("Message", "Unable to resend verification code")) from exc
