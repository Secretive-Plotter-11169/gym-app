from datetime import datetime
import hashlib

def get_password_hash(password: str) -> str:
    """
    Hash a password for secure storage.
    In production, use bcrypt or argon2 instead.
    """
    return hashlib.sha256(password.encode()).hexdigest()


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify if a plain password matches its hash.
    """
    return hashlib.sha256(plain_password.encode()).hexdigest() == hashed_password


def get_timestamp() -> datetime:
    """
    Get current UTC timestamp.
    Useful for audit trails and logging.
    """
    return datetime.utcnow()


def format_error_response(error_code: str, message: str, details: dict = None) -> dict:
    """
    Format error responses consistently across API.
    
    Example:
        format_error_response("USER_NOT_FOUND", "User does not exist", {"user_id": 123})
    """
    response = {
        "error_code": error_code,
        "message": message,
        "timestamp": get_timestamp().isoformat()
    }
    if details:
        response["details"] = details
    return response
