from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db import engine
from app.models.users import User
from app.dependencies import current_user
from app.schemas.users import ProfileUpdate
from app.services.auth import public_user
router=APIRouter(prefix='/api/users',tags=['Users'])
@router.get('/me')
def me(user:User=Depends(current_user)):
    return public_user(user)
@router.post('/me')
def update(body:ProfileUpdate,user:User=Depends(current_user)):
    with Session(engine) as s,s.begin():
        u=s.get(User,user.id);name=body.display_name.strip()
        if not name:raise HTTPException(400,'Введите имя')
        u.display_name=name;return public_user(u)
