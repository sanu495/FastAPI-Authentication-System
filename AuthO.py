from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from passlib.context import CryptContext
from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from fastapi import Depends, HTTPException, status, Request
from Database import get_session
from sqlmodel import Session
from Schema import User
import base64
import hashlib


# --- CONFIGURATION ---

SECRET_KEY = "da50771bb3515e0f6a6714676ae1e4d766b30cc07e4c54254b356c67a3b6036b"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30


# --- SECURITY UTILS ---

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")


# --- PRIVATE HELPER ---

def prehash_password(password:str):
    return base64.b64encode(hashlib.sha256(password.encode()).digest()).decode()


# --- METHODS ---

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(prehash_password(plain_password), hashed_password)

def get_password_hash(password):
    return pwd_context.hash(prehash_password(password))

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta if expires_delta else timedelta(minutes=15))
    to_encode.update({"exp":expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm = ALGORITHM)
    return encoded_jwt


# --- DEPENDENCIES ---

async def get_current_user(request: Request, db: Session = Depends(get_session)):
    credentials_exception = HTTPException(
        status_code = status.HTTP_401_UNAUTHORIZED,
        detail = "Could not validate credentials",
        headers = {"WWW-Authenticate":"Bearer"},
    )
    
    # Get token from cookie
    token = request.cookies.get("access_token")
    
    if not token:
        raise credentials_exception
    
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms = [ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
        
    except JWTError:
        raise credentials_exception
    
    user = db.query(User).filter(User.user_name == username).first()
    if user is None:
        raise credentials_exception
    return user

async def decode_access_token(token: str):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        return None