#This file will be responsible for signing JWTs using your RSA private key.
# Locate the RSA private key
from pathlib import Path
import jwt

# Locate the RSA private key
KEY_DIR = Path(__file__).resolve().parent.parent / "keys"

PRIVATE_KEY_PATH = KEY_DIR / "private_key.pem"

with open(PRIVATE_KEY_PATH, "r") as file:
    PRIVATE_KEY = file.read()


def create_jwt_token(payload: dict) -> str:
    token = jwt.encode(payload,PRIVATE_KEY,algorithm="RS256")
    return token
"""
payload	        Claims we want inside the JWT
PRIVATE_KEY	    Key used to sign the JWT
algorithm	    Signing algorithm, RS256
"""