"""
SQLAlchemy ORM Models
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base
import enum


class OAuthProvider(str, enum.Enum):
    """OAuth provider enumeration"""
    google = "google"
    microsoft = "microsoft"
    zoho = "zoho"


class User(Base):
    """User model"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    name = Column(String(255), nullable=True)
    provider = Column(String(50), nullable=False, index=True)
    provider_user_id = Column(String(255), nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    
    # Relationships
    oauth_tokens = relationship("OAuthToken", back_populates="user", cascade="all, delete-orphan")
    email_cache = relationship("EmailCache", back_populates="user", cascade="all, delete-orphan")


class OAuthToken(Base):
    """OAuth Token model with encrypted tokens"""
    __tablename__ = "oauth_tokens"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    provider = Column(SQLEnum(OAuthProvider), nullable=False)
    email = Column(String(255), nullable=False)
    access_token = Column(Text, nullable=False)  # Encrypted
    refresh_token = Column(Text, nullable=True)  # Encrypted
    expires_at = Column(DateTime, nullable=False)
    scopes = Column(Text, nullable=True)
    api_domain = Column(String(50), nullable=True)  # For Zoho: com, in, eu, etc.
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="oauth_tokens")


class EmailCache(Base):
    """Email cache model for performance optimization"""
    __tablename__ = "email_cache"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    provider = Column(SQLEnum(OAuthProvider), nullable=False)
    message_id = Column(String(255), nullable=False)
    thread_id = Column(String(255), nullable=True)
    subject = Column(Text, nullable=True)
    sender = Column(String(255), nullable=True)
    recipient = Column(String(255), nullable=True)
    snippet = Column(Text, nullable=True)
    body_html = Column(Text, nullable=True)
    has_attachments = Column(Boolean, default=False)
    received_at = Column(DateTime, nullable=True)
    cached_at = Column(DateTime, server_default=func.now())
    
    # Relationships
    user = relationship("User", back_populates="email_cache")
