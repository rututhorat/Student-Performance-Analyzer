
import hashlib
import hmac

from config.database import create_connection

import secrets


def hash_password(password):

    salt = secrets.token_bytes(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        600000
    )

    return (
        f"pbkdf2_sha256$600000$"
        f"{salt.hex()}${password_hash.hex()}"
    )



def verify_password(password, stored_hash):

    try:
        algorithm, iterations, salt_hex, hash_hex = stored_hash.split("$")

        if algorithm != "pbkdf2_sha256":
            return False

        iterations = int(iterations)
        salt = bytes.fromhex(salt_hex)
        expected_hash = bytes.fromhex(hash_hex)

        actual_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt,
            iterations
        )

        return hmac.compare_digest(actual_hash, expected_hash)

    except (ValueError, TypeError, AttributeError):
        return False


def authenticate_user(username, password):

    connection = create_connection()

    if connection is None:
        return None

    cursor = connection.cursor(dictionary=True)

    try:
        query = """
        SELECT user_id, username, password_hash, role
        FROM users
        WHERE username = %s
        """

        cursor.execute(query, (username.strip(),))
        user = cursor.fetchone()

        if user and verify_password(password, user["password_hash"]):
            return {
                "user_id": user["user_id"],
                "username": user["username"],
                "role": user["role"]
            }

        return None

    except Exception:
        return None

    finally:
        cursor.close()
        connection.close()
