"""
Database Models
===============
SQLAlchemy ORM models for persisting agent execution data.
"""

from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, Float, DateTime, Text, JSON
)
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()


class SessionLog(Base):
    """
    Records for agent execution sessions.
    
    Tracks metrics, status, and outcomes for each agent execution.
    """
    
    __tablename__ = 'session_logs'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String(255), unique=True, nullable=False, index=True)
    status = Column(String(50), nullable=False)  # completed, failed, terminated
    
    # Token and cost metrics
    total_tokens = Column(Integer, default=0)
    total_cost_usd = Column(Float, default=0.0)
    
    # Execution metrics
    loops_executed = Column(Integer, default=0)
    api_calls = Column(Integer, default=0)
    duration_seconds = Column(Float, default=0.0)
    
    # Error tracking
    error_message = Column(Text, nullable=True)
    
    # Metadata and timestamps
    session_metadata = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return (
            f"<SessionLog(id={self.id}, session_id='{self.session_id}', "
            f"status='{self.status}', cost=${self.total_cost_usd:.4f})>"
        )


class ThresholdBreach(Base):
    """
    Records for threshold breach events.
    
    Logs incidents where agents exceeded budget or loop limits.
    """
    
    __tablename__ = 'threshold_breaches'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String(255), nullable=False, index=True)
    threshold_type = Column(String(50), nullable=False)  # budget, loops
    
    # Metrics at time of breach
    total_tokens = Column(Integer, default=0)
    total_cost_usd = Column(Float, default=0.0)
    loops_executed = Column(Integer, default=0)
    
    # Breach details
    error_message = Column(Text, nullable=False)
    breach_metadata = Column(JSON, nullable=True)
    
    # Timestamp
    breached_at = Column(DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return (
            f"<ThresholdBreach(id={self.id}, session_id='{self.session_id}', "
            f"type='{self.threshold_type}', cost=${self.total_cost_usd:.4f})>"
        )
