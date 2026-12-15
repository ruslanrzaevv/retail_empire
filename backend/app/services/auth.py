import hashlib, hmac, secrets, time
from app.models.users import AuthSession

ITERATIONS=600000

def hash_password(password):
    salt=secrets.token_bytes(16)
    digest=hashlib.pbkdf2_hmac('sha256',password.encode(),salt,ITERATIONS)
    return f'{salt.hex()}:{digest.hex()}'

def verify_password(password, encoded):
    salt,digest=encoded.split(':')
    actual=hashlib.pbkdf2_hmac('sha256',password.encode(),bytes.fromhex(salt),ITERATIONS)
    return hmac.compare_digest(actual,bytes.fromhex(digest))

def token_hash(token):
    return hashlib.sha256(token.encode()).hexdigest()

def issue_session(s,user):
    token=secrets.token_urlsafe(32)
    s.add(AuthSession(token_hash=token_hash(token),user_id=user.id,expires_at=int(time.time())+86400*7))
    return token

def public_user(user):
    return dict(id=user.id,username=user.username,display_name=user.display_name)
