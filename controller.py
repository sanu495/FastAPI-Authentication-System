from fastapi import APIRouter, Depends, Request, Form, BackgroundTasks
from Model import UserCreate, UserResponse, Token
from sqlmodel import Session
from Database import get_session
from Schema import User
from AuthO import get_current_user, get_password_hash, verify_password, ACCESS_TOKEN_EXPIRE_MINUTES, create_access_token, decode_access_token
from datetime import timedelta
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse, RedirectResponse
from Email.Email_function import reset_success, forget_password, registered, welcomeback, welcome, logout_success


# --- Frontend Directory ---

templates = Jinja2Templates(directory="Frontend")

# --- API ROUTES ---

router = APIRouter()

# --- Get Page --- (Login page, Signup page, Dashboard, Forget_Password, Reset_Password)

@router.get("/sign", name= "Signup_Form", response_class = HTMLResponse)
def signin(request:Request):
    return templates.TemplateResponse("signup.html",{"request":request})

@router.get("/log", name= "Login_Form", response_class = HTMLResponse)
def log(request:Request):
    return templates.TemplateResponse("login.html",{"request":request})

@router.get("/for", name="Forget_Form", response_class = HTMLResponse)
def fort(request:Request):
    return templates.TemplateResponse("forget.html",{"request":request})

@router.get("/reset_form", response_class = HTMLResponse)
def reset_form(request: Request, token: str = None):
    # Check if token exists
    if not token:
        return templates.TemplateResponse("error.html",{"request": request, "error_code": 400, "detail": "Invalid reset link. Token is missing."})
    
    return templates.TemplateResponse("reset.html", {"request": request, "token": token})

@router.get("/success", response_class = HTMLResponse)
def success(request:Request):
    return templates.TemplateResponse("successful.html",{"request":request})

@router.get("/send", response_class = HTMLResponse)
def send(request:Request):
    return templates.TemplateResponse("checkmail.html",{"request":request})

@router.get("/error", response_class = HTMLResponse)
def error(request:Request):
    return templates.TemplateResponse("error.html", {"request":request})


# --- API ENDPOINTS ---


# --- HOMEPAGE --- 


@router.get("/", name= "home", response_class = HTMLResponse)
async def homepage(request:Request, db: Session = Depends(get_session)):
    try:
        # Try to get current user if they're logged in
        current_user = await get_current_user(request, db)
        return templates.TemplateResponse("home.html", {"request": request, "submit": current_user})
    except:
        # User not logged in, show home page without user data
        return templates.TemplateResponse("home.html", {"request": request, "submit": None})


# --- SIGN UP ENDPOINT --- 

@router.post("/signup", response_class = HTMLResponse)
def signup(request:Request, background:BackgroundTasks, user: UserCreate = Form(), db: Session = Depends(get_session)):
    
    # Check if username or email already exists

    existing_user = db.query(User).filter((User.user_name == user.user_name) | (User.email == user.email)).first()
    
    if existing_user:
        return templates.TemplateResponse("error.html",{"request":request,"error_code":401,
                                                        "detail":"Username or Email already registered"})
    
    hashed_password = get_password_hash(user.password)
    new_user = User(user_name=user.user_name, email=user.email, hashed_password=hashed_password)

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

  # Email Message
    
    welcome_data = {"name": new_user.user_name, "email":new_user.email}

    background.add_task(welcome, subject= f"Welcome to Yotzaac, {new_user.user_name}",
                        signup_email = [new_user.email], data = welcome_data)
    
    company_data = {"Username":new_user.user_name, "Useremail":new_user.email}

    background.add_task(registered, subject = "New User Joined in Yotzaac",
                        company_email = ["sanubae5091@gmail.com"], data = company_data) 
    
  # Generate JWT TOKEN after signup

    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(data={"sub":new_user.user_name}, expires_delta=access_token_expires)
    
    response = RedirectResponse(url="/dashboard", status_code = 303)
    response.set_cookie(
        key="access_token", 
        value=access_token, 
        httponly=True,
        max_age=ACCESS_TOKEN_EXPIRE_MINUTES * 60,  # in seconds
        samesite="lax"
    )
    return response



# --- LOGIN ENDPOINT ---

@router.post("/login", response_class = HTMLResponse)
def login(request:Request, background:BackgroundTasks, username:str = Form(...), password:str = Form(), db: Session = Depends(get_session)):
    
    # Authenticate User

    user = db.query(User).filter(User.user_name == username).first()
    
    if not user or not verify_password(password, user.hashed_password):
        return templates.TemplateResponse("error.html",{"request":request,"error_code":401, 
                                                        "detail":"Incorrect Detail Error Please Recheck the Details"})

    # Email Message

    login_data = {"name": user.user_name}

    background.add_task(welcomeback, subject = f"We miss you so much, {user.user_name}",
                        login_email = [user.email], data = login_data)

    # Generate JWT TOKEN 

    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(data={"sub":username}, expires_delta=access_token_expires)

    response = RedirectResponse(url="/dashboard", status_code = 303)
    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        max_age=ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        samesite="lax")
    return response 


@router.get("/dashboard", name= "dashboard", response_class = HTMLResponse)
def protected_dashboard(request:Request, current_user: User = Depends(get_current_user)):
    return templates.TemplateResponse("dashboard.html",{"request":request, "submit":current_user})


# --- LOGOUT ENDPOINT ---

@router.post("/logout", response_class = HTMLResponse)
@router.get("/logout", response_class = HTMLResponse)
def logout(request:Request, background:BackgroundTasks, 
           current_user: User = Depends(get_current_user), db: Session = Depends(get_session)):

    # Email Message

    logout_data = {"name":current_user.user_name}

    background.add_task(logout_success, subject= f"We Hope to see you again to Yotzaac, {current_user.user_name}",
                        logout_email= [current_user.email],
                        data= logout_data)
    
    # Response Model

    response = RedirectResponse(url="/", status_code=303)
    response.delete_cookie(key="access_token")
    return response

# --- FORGET PASSWORD ENDPOINT ---

@router.post("/forget_password", response_class = HTMLResponse)
def forget_logic(request:Request, background: BackgroundTasks, email: str = Form(...), db: Session = Depends(get_session)):
    
    # Verify Email exists

    user = db.query(User).filter(User.email == email).first()

    if not user:
        return templates.TemplateResponse("error.html", {"request":request,"error_code": 404, "detail":"Email Doesn't Exist in our Records"})
    
    access_token_expires = timedelta(minutes=15)
    reset_token = create_access_token(data={"sub":user.user_name, "type":"reset"}, expires_delta=access_token_expires)

    # Sending Reset Link to User Email

    base_url = "http://127.0.0.1:8000"
    reset_link = f"{base_url}/reset_form?token={reset_token}"

    # Email Sending Message

    reset_body = {"name": user.user_name,"email":user.email, "link":reset_link}

    background.add_task(forget_password, subject="Yotzaac send you link for Reset Password",
                        reset_email= [user.email],
                        data= reset_body)
    
    # Response Model

    return templates.TemplateResponse("checkmail.html", {"request":request, "email_data": user.email})

# --- RESET PASSWORD ENDPOINT ---

@router.post("/reset_password", response_class = HTMLResponse)
async def reset_password_logic(request:Request, background: BackgroundTasks,
                                token:str = Form(...), 
                                new_password:str = Form(...), 
                                confirm_password: str = Form(...), db: Session = Depends(get_session)):

    # Validate Password Match

    if new_password != confirm_password:
        return templates.TemplateResponse("error.html", {"request":request, "error_code":400, "detail":"Passwords do not match"})
    
    # Verify Token

    payload = await decode_access_token(token)
    if not payload:
        return templates.TemplateResponse("error.html", {"request":request, "error_code":400, "detail":"Invalid or Expires Token"})
    
    username = payload.get("sub")

    # Get User and Update Password

    user = db.query(User).filter(User.user_name == username).first()

    if not user:
        return templates.TemplateResponse("error.html", {"request":request, "error_code":404, "detail":"User not found."})
    
    # Hash the new password
    
    user.hashed_password = get_password_hash(new_password)
    db.add(user)
    db.commit()

    # Email Message

    success_data = {"name":user.user_name, "email":user.email}

    background.add_task(reset_success, subject="Password Reset Successfully",
                        success_email=[user.email],
                        data=success_data)

    return templates.TemplateResponse("successful.html", {"request":request})
    




   