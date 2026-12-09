
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

ph=PasswordHasher()
DUMMY_PASSWORD_HASH = ph.hash("authforge-dummy-password")
def hash_password(password:str)->str:
    return ph.hash(password) #hashed_password looks like-->$argon2id$v=19$m=65536,t=3,p=4$SALT_VALUE$HASH_VALUE

def verify_password(password:str ,hashed_password:str)->bool:
    try:
        return ph.verify(hashed_password,password)
    except VerifyMismatchError:
        return False