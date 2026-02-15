# FastAPI Authentication System

A production-ready authentication system built with FastAPI, featuring secure user management, JWT token-based authentication, and comprehensive email notifications.

## Features

- 🔐 **Secure Authentication**: JWT token-based auth with httpOnly cookies
- 🔑 **Password Security**: SHA-256 pre-hashing + bcrypt for double-layer protection
- 📧 **Email Notifications**: Automated emails for signup, login, logout, and password resets
- 🔄 **Password Reset**: Secure forgot password flow with time-limited reset tokens
- 🎨 **Frontend Templates**: Pre-built HTML templates for all auth pages
- 💾 **MySQL Database**: SQLModel ORM with MySQL backend
- 🚀 **FastAPI Framework**: High-performance async Python web framework

## Tech Stack

- **Backend**: FastAPI, Python 3.x
- **Database**: MySQL with SQLModel ORM
- **Authentication**: JWT (jose), OAuth2, bcrypt, passlib
- **Email**: fastapi-mail with Jinja2 templates
- **Frontend**: HTML templates with Jinja2

## Key Components

- User registration and login
- Protected dashboard routes
- Forgot password with email verification
- Token-based password reset
- Background email tasks
- Session management with cookies