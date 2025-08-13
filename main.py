from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from config.database import Base, engine, SessionLocal
from models.users import User
from schemas.users import CreateUser, Token
from uuid import uuid4, UUID
from datetime import timedelta, datetime
from typing import Annotated

from passlib.context import CryptContext
import jwt

app = FastAPI()

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauthbearer = OAuth2PasswordBearer(tokenUrl="token")

SECRET_KEY = "09d25e094faa6ca2556c818166b7a9563b93f7099f6f0f4caa6cf63b88e8d3e7"
ALGORITHM = "HS256"

# Create tables in the database
Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.post("/token", response_model=Token)
async def login(form_data: Annotated[OAuth2PasswordRequestForm, Depends()], db: Session = Depends(get_db)):
    try:
        user = db.query(User).filter(
            User.username == form_data.username).first()
        if not user:
            return HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User with this username doesnt exist!!")
        if not pwd_context.verify(form_data.password, user.password):
            return HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Password incorrect")
        token = await create_access_token(
            username=user.username, id=user.id, time=timedelta(minutes=20))
        # "0028766519 Unity Bank"

        return Token(access_token=token, token_type="bearer")

    except Exception as e:
        raise HTTPException(status_code=500, detail=e)


async def create_access_token(username: str, id: str, time: timedelta):
    encode = {'sub': username, 'id': str(id)}
    expires = datetime.utcnow() + time
    encode.update({'exp': expires})
    return jwt.encode(encode, SECRET_KEY, algorithm=ALGORITHM)


async def get_current_user(token: Annotated[str, Depends(oauthbearer)]):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=ALGORITHM)
        username = payload.get("sub")
        id = payload.get("id")
        if not username or not id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="user not valid")

        return {
            "id": id,
            "username": username,
        }

    except Exception as e:
        print(e)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="user not valid")


@app.get("/user")
async def get_user(user=Depends(get_current_user)):
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="user not valid")
    else:
        return user


@app.post("/", status_code=status.HTTP_201_CREATED)
async def create_user(body: CreateUser, db: Session = Depends(get_db)):
    try:
        id = uuid4()
        password = pwd_context.hash(body.password)
        new_user = User(id=id, username=body.username,
                        email=body.email, password=password)

        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        return {
            "success": True,
            "data": new_user,
            "message": f"User created with id {id}"
        }

    except Exception:
        raise HTTPException(status_code=505, detail="Internal server error")


@app.get("/")
async def get_users(db: Session = Depends(get_db)):
    try:

        users = db.query(User).all()
        return {
            "success": True,
            "data": users,
            "message": "Fetched all users"
        }

    except Exception as e:
        print(e)
        raise HTTPException(status_code=500, detail="Internal server error")


@app.get("/{id}")
async def get_users(id: UUID, db: Session = Depends(get_db)):
    try:

        user = db.query(User).filter(User.id == id).first()
        return {
            "success": True,
            "data": user,
            "message": "Fetched all user"
        }

    except Exception as e:
        print(e)
        raise HTTPException(status_code=500, detail="Internal server error")


@app.delete("/{id}")
async def get_users(id: UUID, db: Session = Depends(get_db)):
    try:

        user = db.query(User).filter(User.id == id).first()

        if user is None:
            raise HTTPException(status_code=404, detail="User not found")

        db.delete(user)
        db.commit()
        return {
            "success": True,
            "data": user,
            "message": "Fetched all user"
        }

    except Exception as e:
        print(e)
        raise HTTPException(status_code=500, detail="Internal server error")
