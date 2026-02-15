from fastapi_mail import ConnectionConfig, MessageSchema, MessageType, FastMail
from dotenv import load_dotenv
from typing import List, Dict
import os

load_dotenv()


 # --- LOAD ENV INTO CLASS

class Envs:
    MAIL_USERNAME=os.getenv("MAIL_USERNAME")
    MAIL_PASSWORD=os.getenv("MAIL_PASSWORD")
    MAIL_FROM=os.getenv("MAIL_FROM")
    MAIL_PORT=int(os.getenv("MAIL_PORT"))
    MAIL_SERVER=os.getenv("MAIL_SERVER")
    MAIL_FROM_NAME=os.getenv("MAIL_FROM_NAME")


# CREATE A CONNECTION CONFIG


conf = ConnectionConfig(
    MAIL_USERNAME=Envs.MAIL_USERNAME,
    MAIL_PASSWORD=Envs.MAIL_PASSWORD,
    MAIL_FROM=Envs.MAIL_FROM,
    MAIL_PORT=Envs.MAIL_PORT,
    MAIL_SERVER=Envs.MAIL_SERVER,
    MAIL_FROM_NAME=Envs.MAIL_FROM_NAME,
    MAIL_STARTTLS=True,
    MAIL_SSL_TLS=False,
    USE_CREDENTIALS=True,
    TEMPLATE_FOLDER="Email_templates"
)

fmail = FastMail(conf)


# --- EMAIL FUNCTIONS --- 


async def welcome(subject:str, signup_email:List, data:Dict | List):            # SIGN UP WELCOME MESSAGE
    sign_up = MessageSchema(
        subject=subject,
        recipients=signup_email,
        template_body=data,
        subtype=MessageType.html)

    await fmail.send_message(sign_up, template_name="welcome.html")


async def welcomeback(subject:str, login_email:List, data:Dict | List):         # LOGIN WELCOME BACK MESSAGE
    login = MessageSchema(
        subject=subject,
        recipients=login_email,
        template_body=data,
        subtype=MessageType.html)
    
    await fmail.send_message(login, template_name="welcomeback.html")


async def registered(subject:str, company_email:List, data:Dict | List):        # MESSAGE TO COMPANY TO NOTIFY FOR NEW USER SIGN UP
    new_user = MessageSchema(
        subject=subject,
        recipients=company_email,
        template_body=data,
        subtype=MessageType.html)
    
    await fmail.send_message(new_user, template_name="Register.html")


async def forget_password(subject:str, reset_email:List, data:Dict | List):      # FORGET PASSWORD RESET LINK MESSAGE
    reset = MessageSchema(
        subject=subject,
        recipients=reset_email,
        template_body=data,
        subtype=MessageType.html)
    
    await fmail.send_message(reset, template_name="resetpassword.html")

async def reset_success(subject:str, success_email:List, data:Dict | List):       # RESET PASSWORD SUCCESSFULLY MESSAGE
    success = MessageSchema(
        subject=subject,
        recipients=success_email,
        template_body=data,
        subtype=MessageType.html)
    
    await fmail.send_message(success, template_name="successpassword.html")

async def logout_success(subject:str, logout_email:List, data: Dict | List):     # LOGOUT SUCCESS MESSAGE
    logout = MessageSchema(
        subject=subject,
        recipients=logout_email,
        template_body=data,
        subtype=MessageType.html)
    
    await fmail.send_message(logout, template_name="logout.html")

   


