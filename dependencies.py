from fastapi import Depends, HTTPException
from main import SECRET_KEY, ALGORITHM, oauth2_schema
from models import db, User
from sqlalchemy.orm import sessionmaker, Session
from jose import jwt, JWTError

def get_session():
    try:
        Session = sessionmaker(bind=db)
        session = Session()
        yield session
    finally:
        session.close()

def verify_token(token: str = Depends(oauth2_schema), session: Session = Depends(get_session)):
    try:
        dic_info = jwt.decode(token, SECRET_KEY, ALGORITHM)
        user_id = int(dic_info.get("sub"))
    except JWTError as erro:
        raise HTTPException(status_code=401, detail=f"Acesso negado. {erro}")

    user = session.query(User).filter(User.id==user_id).first()

    if not user:
        raise HTTPException(status_code=401, detail="Acesso inválido.")
    
    return user