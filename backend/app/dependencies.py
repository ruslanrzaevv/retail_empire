import time
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from app.db import engine
from app.models.users import User, AuthSession
from app.services.auth import token_hash
bearer=HTTPBearer(auto_error=False)
def current_user(credentials: HTTPAuthorizationCredentials | None=Depends(bearer)):
    if credentials:
        with Session(engine) as s:
            auth=s.get(AuthSession,token_hash(credentials.credentials))
            if auth and auth.expires_at>time.time():
                user=s.get(User,auth.user_id)
                if user: return user
    raise HTTPException(401,'Войдите в аккаунт',headers={'WWW-Authenticate':'Bearer'})
