from typing import BinaryIO
import boto3
from botocore.exceptions import ClientError

# s3servie
class S3Service:
    def __init__(
        self,
        bucket_name: str,
        region: str,
        aws_access_key_id: str = None,
        aws_secret_access_key: str = None,
        aws_session_token: str = None,
    ):
        if not bucket_name:
            raise ValueError("S3_BUCKET_NAME is required")

        self.bucket_name = bucket_name
        self.client = boto3.client(
            "s3",
            region_name=region,
            aws_access_key_id=aws_access_key_id,
            aws_secret_access_key=aws_secret_access_key,
            aws_session_token=aws_session_token,
        )

    def upload_fileobj(self, file_obj: BinaryIO, key: str, content_type: str = None) -> int:
        file_obj.stream.seek(0, 2)
        file_size = file_obj.stream.tell()
        file_obj.stream.seek(0)

        extra_args = {}
        if content_type:
            extra_args["ContentType"] = content_type

        self.client.upload_fileobj(file_obj, self.bucket_name, key, ExtraArgs=extra_args)
        return file_size

    def delete_file(self, key: str) -> None:
        self.client.delete_object(Bucket=self.bucket_name, Key=key)

    def generate_download_url(self, key: str, expires_in: int = 300) -> str:
        return self.client.generate_presigned_url(
            "get_object",
            Params={"Bucket": self.bucket_name, "Key": key},
            ExpiresIn=expires_in,
        )

    def generate_share_url(self, key: str, expires_in: int = 3600) -> str:
        return self.generate_download_url(key=key, expires_in=expires_in)

    def test_bucket_access(self) -> None:
        try:
            self.client.head_bucket(Bucket=self.bucket_name)
        except ClientError as exc:
            raise RuntimeError("Unable to access S3 bucket. Check credentials and bucket policy.") from exc
