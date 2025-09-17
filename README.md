# Backend (FastAPI)

This folder contains the FastAPI backend for the Personalized Book Recommendation System 📚.

## Features
- User authentication (login/signup)
- Track user reading history, ratings, preferences
- Book recommendation APIs (SQL + pattern analysis)

## Setup
1. Create a Python virtual environment:
   ```powershell
   python -m venv venv
   venv\Scripts\activate
   ```
2. Install dependencies:
   ```powershell
   pip install fastapi uvicorn mysql-connector-python passlib python-jose
   ```
3. Configure database connection in `app/config.py`.
4. Run the server:
   ```powershell
   uvicorn app.main:app --reload
   ```

---
