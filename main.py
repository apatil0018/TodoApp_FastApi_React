from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel
from passlib.context import CryptContext
from jose import JWTError, jwt
from datetime import datetime, timedelta
from typing import Optional, List

# -------------------- CONFIG --------------------
SECRET_KEY = "mysecretkey"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

app = FastAPI()


from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # 👈 React app ka URL
    allow_credentials=True,
    allow_methods=["*"],   # GET, POST, PUT, DELETE sab allowed
    allow_headers=["*"],   # Headers allowed (Authorization bhi)
)


# -------------------- MODELS --------------------
class User(BaseModel):
    username: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

class Todo(BaseModel):
    id: int
    title: str
    completed: bool = False

# -------------------- DB (In-memory for demo) --------------------
fake_users_db = {}
fake_todos_db = []

# -------------------- UTILS --------------------
def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=15))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def get_current_user(token: str = Depends(oauth2_scheme)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None or username not in fake_users_db:
            raise credentials_exception
        return username
    except JWTError:
        raise credentials_exception

# -------------------- AUTH --------------------
@app.post("/register")
def register(user: User):
    if user.username in fake_users_db:
        raise HTTPException(status_code=400, detail="User already exists")
    hashed_password = get_password_hash(user.password)
    fake_users_db[user.username] = {"username": user.username, "password": hashed_password}
    return {"msg": "User registered successfully"}

@app.post("/login", response_model=Token)
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    user = fake_users_db.get(form_data.username)
    if not user or not verify_password(form_data.password, user["password"]):
        raise HTTPException(status_code=400, detail="Incorrect username or password")
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": form_data.username}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

# -------------------- TODOS --------------------
@app.get("/todos/", response_model=List[Todo])
def get_todos(current_user: str = Depends(get_current_user)):
    return [todo for todo in fake_todos_db if todo["user"] == current_user]

@app.post("/todos/")
def add_todo(todo: dict, current_user: str = Depends(get_current_user)):
    new_todo = {
        "id": len(fake_todos_db) + 1,
        "title": todo["title"],
        "completed": False,
        "user": current_user,
    }
    fake_todos_db.append(new_todo)
    return new_todo

@app.put("/todos/{todo_id}")
def update_todo(todo_id: int, updated_todo: dict, current_user: str = Depends(get_current_user)):
    for todo in fake_todos_db:
        if todo["id"] == todo_id and todo["user"] == current_user:
            # Title update
            if "title" in updated_todo:
                todo["title"] = updated_todo["title"]
            # Completed toggle/update
            if "completed" in updated_todo:
                todo["completed"] = updated_todo["completed"]
            return todo
    raise HTTPException(status_code=404, detail="Todo not found")


@app.delete("/todos/{todo_id}")
def delete_todo(todo_id: int, current_user: str = Depends(get_current_user)):
    for todo in fake_todos_db:
        if todo["id"] == todo_id and todo["user"] == current_user:
            fake_todos_db.remove(todo)
            return {"msg": "Todo deleted"}
    raise HTTPException(status_code=404, detail="Todo not found")
