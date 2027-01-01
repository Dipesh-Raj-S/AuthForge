#This file will be responsible for signing JWTs using your RSA private key.
# Locate the RSA private key
# Responsible for signing JWTs and preparing public keys for JWKS.
import base64
from pathlib import Path
import jwt
from cryptography.hazmat.primitives import serialization

# Locate RSA keys
KEY_DIR = Path(__file__).resolve().parent.parent / "keys"

PRIVATE_KEY_PATH = KEY_DIR / "private_key.pem"
PUBLIC_KEY_PATH = KEY_DIR / "public_key.pem"
#.pem file (Privacy-Enhanced Mail)

# Load private key (used for signing JWTs)
with open(PRIVATE_KEY_PATH, "r") as file:
    PRIVATE_KEY = file.read()

# Load public key (used for verifying JWTs) . PEM loading functions expect bytes. Therefore, we open the public-key file in binary mode.
with open(PUBLIC_KEY_PATH, "rb") as file:
    PUBLIC_KEY = serialization.load_pem_public_key(file.read())
    #It reads the PEM contents and converts them into a Python public-key object that we can work with programmatically.
    #We haven't exposed the public key through an API yet. We're just loading it.

def create_jwt_token(payload: dict) -> str:
    token = jwt.encode(payload, PRIVATE_KEY, algorithm="RS256",headers={"kid":KEY_ID})
    return token

# Extract RSA public numbers (n,e)- to represent the RSApublic key using its mathemeatical components rather than exposing the PEM text 
PUBLIC_NUMBERS = PUBLIC_KEY.public_numbers() #public_numbers() returns an object containing the public RSA parameters.

MODULUS = PUBLIC_NUMBERS.n   #large integer
EXPONENT = PUBLIC_NUMBERS.e  # Usually 65537

def int_to_base64url(value: int) -> str:
    # Convert integer into bytes
    byte_length = (value.bit_length() + 7) // 8
    value_bytes = value.to_bytes(byte_length, byteorder="big")

    # Base64URL encode
    encoded = base64.urlsafe_b64encode(value_bytes)

    # Remove padding and convert to string
    return encoded.rstrip(b"=").decode("ascii")

N = int_to_base64url(MODULUS) #Base64URL-encoded RSA modulus
E = int_to_base64url(EXPONENT) #Base64URL-encoded RSA public exponent.

#Why are we doing this? Because the JWK specification represents RSA public-key parameters n and e as Base64URLUInt values.

KEY_ID = "authforge-key-1"

JWKS = {
    "keys": [
        {
            "kty": "RSA",
            "use": "sig",
            "alg": "RS256",
            "kid": KEY_ID,
            "n": N,
            "e": E
        }
    ]
}

"""
Field	Purpose
keys	Collection of public keys
kty	    Key type: RSA
use	    Intended use: signature
alg	    Signing algorithm
kid	    Unique identifier for this key
n	    Encoded RSA modulus
e	    Encoded RSA exponent

Important: kid
We assign the same kid to the JWT header and the JWKS entry.
"""