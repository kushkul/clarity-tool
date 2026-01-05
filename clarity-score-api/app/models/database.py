from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Text, ForeignKey, Index
from sqlalchemy.ext.asyncio import AsyncAttrs
from sqlalchemy.orm import DeclarativeBase, relationship
from datetime import datetime

# Base class for all models
class Base(AsyncAttrs, DeclarativeBase):
    pass

# User model
class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=True)
    role = Column(String(50), default="user")  # user, admin, enterprise_admin
    org_id = Column(Integer, ForeignKey("organizations.id"), nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    organization = relationship("Organization", back_populates="users")
    analyses = relationship("Analysis", back_populates="user", cascade="all, delete-orphan")
    settings = relationship("UserSettings", back_populates="user", uselist=False, cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<User(id={self.id}, email={self.email}, org_id={self.org_id})>"


# Organization model
class Organization(Base):
    __tablename__ = "organizations"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    domain = Column(String(255), unique=True, nullable=True)  # e.g., "company.com"
    threshold = Column(Integer, default=70)  # Minimum score threshold
    executive_threshold = Column(Integer, default=80)
    subscription_tier = Column(String(50), default="free")  # free, pro, enterprise
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    users = relationship("User", back_populates="organization")
    settings = relationship("OrganizationSettings", back_populates="organization", uselist=False, cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Organization(id={self.id}, name={self.name})>"


# Analysis model (stores each text analysis)
class Analysis(Base):
    __tablename__ = "analyses"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    text_hash = Column(String(64), nullable=False, index=True)  # SHA-256 hash
    text_length = Column(Integer, nullable=False)
    
    # Scores
    overall_score = Column(Float, nullable=False, index=True)
    clarity_score = Column(Float, nullable=False)
    directness_score = Column(Float, nullable=False)
    action_score = Column(Float, nullable=False)
    structure_score = Column(Float, nullable=False)
    
    # Metadata
    context = Column(String(50), nullable=True)  # slack, gmail, gdocs, executive
    meets_threshold = Column(Boolean, nullable=False)
    was_sent = Column(Boolean, default=False)
    was_overridden = Column(Boolean, default=False)
    
    # Performance
    analysis_time_ms = Column(Integer, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    
    # Relationships
    user = relationship("User", back_populates="analyses")
    issues = relationship("AnalysisIssue", back_populates="analysis", cascade="all, delete-orphan")
    
    # Indexes for common queries
    __table_args__ = (
        Index('idx_user_created', 'user_id', 'created_at'),
        Index('idx_score_created', 'overall_score', 'created_at'),
    )
    
    def __repr__(self):
        return f"<Analysis(id={self.id}, user_id={self.user_id}, score={self.overall_score})>"


# Analysis Issue model (stores individual issues found)
class AnalysisIssue(Base):
    __tablename__ = "analysis_issues"
    
    id = Column(Integer, primary_key=True, index=True)
    analysis_id = Column(Integer, ForeignKey("analyses.id"), nullable=False, index=True)
    
    issue_type = Column(String(100), nullable=False, index=True)  # passive_voice, hedge_words, etc.
    severity = Column(String(20), nullable=False)  # high, medium, low
    message = Column(Text, nullable=False)
    suggestion = Column(Text, nullable=True)
    
    location_start = Column(Integer, nullable=True)
    location_end = Column(Integer, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    analysis = relationship("Analysis", back_populates="issues")
    
    def __repr__(self):
        return f"<AnalysisIssue(id={self.id}, type={self.issue_type}, severity={self.severity})>"


# User Settings model
class UserSettings(Base):
    __tablename__ = "user_settings"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    
    # Extension settings
    enabled = Column(Boolean, default=True)
    threshold = Column(Integer, default=70)
    show_breakdown = Column(Boolean, default=True)
    auto_analyze = Column(Boolean, default=True)
    
    # Notification preferences
    daily_summary = Column(Boolean, default=True)
    weekly_report = Column(Boolean, default=True)
    
    # Custom thresholds per context
    slack_threshold = Column(Integer, nullable=True)
    email_threshold = Column(Integer, nullable=True)
    docs_threshold = Column(Integer, nullable=True)
    
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="settings")
    
    def __repr__(self):
        return f"<UserSettings(user_id={self.user_id}, enabled={self.enabled})>"


# Organization Settings model
class OrganizationSettings(Base):
    __tablename__ = "organization_settings"
    
    id = Column(Integer, primary_key=True, index=True)
    org_id = Column(Integer, ForeignKey("organizations.id"), unique=True, nullable=False)
    
    # Organizational policies
    enforce_threshold = Column(Boolean, default=True)
    allow_override = Column(Boolean, default=True)
    require_approval = Column(Boolean, default=False)  # For certain contexts
    
    # Analytics settings
    track_analytics = Column(Boolean, default=True)
    share_analytics_with_users = Column(Boolean, default=True)
    
    # Integration settings
    slack_enabled = Column(Boolean, default=True)
    gmail_enabled = Column(Boolean, default=True)
    gdocs_enabled = Column(Boolean, default=True)
    
    # Custom branding (enterprise)
    custom_branding = Column(Boolean, default=False)
    brand_color = Column(String(7), nullable=True)  # Hex color
    logo_url = Column(String(500), nullable=True)
    
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    organization = relationship("Organization", back_populates="settings")
    
    def __repr__(self):
        return f"<OrganizationSettings(org_id={self.org_id})>"


# Analytics Aggregate model (pre-computed daily stats for performance)
class AnalyticsDaily(Base):
    __tablename__ = "analytics_daily"
    
    id = Column(Integer, primary_key=True, index=True)
    org_id = Column(Integer, ForeignKey("organizations.id"), nullable=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    date = Column(DateTime, nullable=False, index=True)
    
    # Aggregated metrics
    total_analyses = Column(Integer, default=0)
    average_score = Column(Float, nullable=True)
    messages_sent = Column(Integer, default=0)
    messages_blocked = Column(Integer, default=0)
    messages_overridden = Column(Integer, default=0)
    
    # Score breakdowns
    avg_clarity = Column(Float, nullable=True)
    avg_directness = Column(Float, nullable=True)
    avg_action = Column(Float, nullable=True)
    avg_structure = Column(Float, nullable=True)
    
    # Top issues (JSON or comma-separated)
    top_issues = Column(Text, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Unique constraint
    __table_args__ = (
        Index('idx_org_user_date', 'org_id', 'user_id', 'date', unique=True),
    )
    
    def __repr__(self):
        return f"<AnalyticsDaily(date={self.date}, org_id={self.org_id}, avg_score={self.average_score})>"


# API Key model (for external integrations)
class ApiKey(Base):
    __tablename__ = "api_keys"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    key_hash = Column(String(64), unique=True, nullable=False, index=True)
    name = Column(String(255), nullable=False)  # User-friendly name
    
    # Permissions
    scopes = Column(String(500), nullable=True)  # comma-separated: analyze,analytics,admin
    
    # Usage tracking
    last_used_at = Column(DateTime, nullable=True)
    usage_count = Column(Integer, default=0)
    rate_limit = Column(Integer, default=1000)  # requests per hour
    
    # Status
    is_active = Column(Boolean, default=True)
    expires_at = Column(DateTime, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f"<ApiKey(id={self.id}, name={self.name}, user_id={self.user_id})>"


# Audit Log model (for compliance and debugging)
class AuditLog(Base):
    __tablename__ = "audit_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    org_id = Column(Integer, ForeignKey("organizations.id"), nullable=True, index=True)
    
    action = Column(String(100), nullable=False, index=True)  # login, analyze, override, etc.
    resource_type = Column(String(50), nullable=True)  # user, analysis, settings
    resource_id = Column(Integer, nullable=True)
    
    details = Column(Text, nullable=True)  # JSON string with additional info
    ip_address = Column(String(45), nullable=True)  # IPv6 compatible
    user_agent = Column(String(500), nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    
    __table_args__ = (
        Index('idx_user_action_created', 'user_id', 'action', 'created_at'),
    )
    
    def __repr__(self):
        return f"<AuditLog(id={self.id}, action={self.action}, user_id={self.user_id})>"


# Feedback model (for user feedback on analyses)
class Feedback(Base):
    __tablename__ = "feedback"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    analysis_id = Column(Integer, ForeignKey("analyses.id"), nullable=True)
    
    rating = Column(Integer, nullable=True)  # 1-5 stars
    feedback_type = Column(String(50), nullable=False)  # helpful, inaccurate, bug
    comment = Column(Text, nullable=True)
    
    # Was this feedback acted upon?
    status = Column(String(50), default="pending")  # pending, reviewed, resolved
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f"<Feedback(id={self.id}, type={self.feedback_type}, rating={self.rating})>"