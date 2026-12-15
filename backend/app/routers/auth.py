from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.db import engine
from app.models.users import User, AuthSession
from app.schemas.users import Login, Register
from app.services.auth import hash_password, verify_password, issue_session, public_user, token_hash
from app.services.bootstrap import create_game
from app.dependencies import current_user, bearer
router=APIRouter(prefix='/api/auth',tags=['Auth'])

@router.post('/register')
def register(body:Register):
    try:
        with Session(engine) as s,s.begin():
            name=body.username.lower()
            if s.scalar(select(User).where(User.username==name)): raise HTTPException(409,'Логин уже занят')
            display=body.display_name.strip()
            if not display: raise HTTPException(400,'Введите имя')
            g=create_game(s)
            user=User(username=name,display_name=display,password_hash=hash_password(body.password),game_id=g.id)
            s.add(user);s.flush()
            return dict(token=issue_session(s,user),user=public_user(user))
    except IntegrityError:
        raise HTTPException(409,'Логин уже занят')

@router.post('/login')
def login(body:Login):
    with Session(engine) as s,s.begin():
        user=s.scalar(select(User).where(User.username==body.username.lower()))
        if not user or not verify_password(body.password,user.password_hash): raise HTTPException(401,'Неверный логин или пароль')
        return dict(token=issue_session(s,user),user=public_user(user))

@router.post('/logout')
def logout(user:User=Depends(current_user),credentials=Depends(bearer)):
    with Session(engine) as s,s.begin():
        session=s.get(AuthSession,token_hash(credentials.credentials))
        if session:s.delete(session)
    return {'ok':True}
