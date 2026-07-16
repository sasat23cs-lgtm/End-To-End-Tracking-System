"""
Shared Flask extension instances.
Kept in their own module so models/, routes/ and app.py can all import
the same instance without circular-import problems.
"""
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from flask_wtf import CSRFProtect

db = SQLAlchemy()
jwt = JWTManager()
cors = CORS()
csrf = CSRFProtect()
