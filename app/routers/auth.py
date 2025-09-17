from fastapi import APIRouter, HTTPException, Depends
from app.schemas.user import UserCreate, UserLogin, UserOut
from app.db import get_connection
from passlib.context import CryptContext
from jose import jwt
from app.config import SECRET_KEY, ALGORITHM
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter(prefix="/auth", tags=["auth"])
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

@router.post("/signup", response_model=UserOut)
def signup(user: UserCreate):
    try:
        logger.info(f"Signup attempt for username: {user.username}, email: {user.email}")
        
        conn = get_connection()
        cursor = conn.cursor()
        
        # Check if user exists
        logger.info("Checking if username or email already exists")
        cursor.execute("SELECT id FROM Users WHERE username=%s OR email=%s", (user.username, user.email))
        existing_user = cursor.fetchone()
        
        if existing_user:
            logger.warning(f"Username or email already exists: {user.username}, {user.email}")
            raise HTTPException(status_code=400, detail="Username or email already exists")
        
        # Create new user
        logger.info("Creating new user")
        hashed_pw = pwd_context.hash(user.password)
        cursor.execute("INSERT INTO Users (username, email, password_hash) VALUES (%s, %s, %s)", 
                      (user.username, user.email, hashed_pw))
        conn.commit()
        
        # Get the new user ID
        user_id = cursor.lastrowid
        logger.info(f"New user created with ID: {user_id}")
        
        return UserOut(id=user_id, username=user.username, email=user.email)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error during signup: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@router.post("/login")
def login(user: UserLogin):
    try:
        logger.info(f"Login attempt for username: {user.username}")
        
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        
        # Get user by username
        logger.info("Querying for user")
        cursor.execute("SELECT * FROM Users WHERE username=%s", (user.username,))
        db_user = cursor.fetchone()
        
        # Check credentials
        if not db_user:
            logger.warning(f"User not found: {user.username}")
            raise HTTPException(status_code=401, detail="Invalid credentials")
            
        if not pwd_context.verify(user.password, db_user.get('password_hash', '')):
            logger.warning(f"Invalid password for user: {user.username}")
            raise HTTPException(status_code=401, detail="Invalid credentials")
        
        # Generate JWT token
        logger.info(f"Login successful for user: {user.username}")
        token = jwt.encode({"sub": str(db_user['id'])}, SECRET_KEY, algorithm=ALGORITHM)
        
        return {"access_token": token, "token_type": "bearer"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error during login: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")
