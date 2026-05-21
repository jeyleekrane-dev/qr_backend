"""#To prevent students from taking a photo of a QR code and sending it to their friends, we need Time-Sensitive QRs.

We will embed the session_id and a timestamp into a JWT.

The QR code will "expire" every 30 seconds.

The Flutter app will refresh the image automatically."""


import jwt
from django.conf import settings
from datetime import datetime, timedelta


class QRService:
    @staticmethod
    def generate_session_token(session_id):
        """
        Generates a JWT token containing the session ID and an expiration time, which can be encoded into a QR code.

        :param session_id: The ID of the attendance session for which the QR code is being generated.
        :return: A JWT token as a string that can be encoded into a QR code.
        """
        payload = {
            'session_id': str(session_id),
            'exp': datetime.utcnow() + timedelta(seconds=5),  # Token expires in 5 seconds
            'iat': datetime.utcnow()  # the time the token is_been Issued at time
        }
        token = jwt.encode(payload, settings.SECRET_KEY, algorithm='HS256')
        return token

    @staticmethod
    def verify_session_token(token, session_id):
        """
        Verifies the JWT token from the QR code and extracts the session ID if the token is valid and not expired.

        :param token: The JWT token extracted from the scanned QR code.
        :return: The session ID if the token is valid, or None if the token is invalid or expired.
        """
        try:
            payload = jwt.decode(
                token, settings.SECRET_KEY, algorithms=['HS256'])
            if payload.get('session_id') != str(session_id):
                print("Session ID mismatch.")
                return False
            return True, payload.get('session_id')
        except jwt.ExpiredSignatureError:
            # Token has expired
            print("QR code has expired.")
            return False, None
        except jwt.InvalidTokenError:
            # Token is invalid
            print("Invalid QR code.")
            return False, None
