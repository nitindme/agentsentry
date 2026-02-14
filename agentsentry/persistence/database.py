"""
Database Logger
===============
SQLAlchemy-based logging for agent execution events and metrics.
"""

import logging
from typing import Any, Dict, Optional
from datetime import datetime
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session

from agentsentry.persistence.models import Base, SessionLog, ThresholdBreach

logger = logging.getLogger(__name__)


class DatabaseLogger:
    """
    Logs agent execution events to PostgreSQL database using SQLAlchemy.
    
    Provides hooks for recording session metrics, threshold breaches,
    and other audit events.
    """
    
    def __init__(self, database_url: Optional[str] = None):
        """
        Initialize database logger.
        
        Args:
            database_url: SQLAlchemy database URL. If None, uses environment variable
                         DATABASE_URL or defaults to SQLite for development.
        """
        import os
        
        self.database_url = (
            database_url or 
            os.getenv('DATABASE_URL', 'sqlite:///agentsentry.db')
        )
        
        # Create engine and session factory
        self.engine = create_engine(self.database_url)
        self.SessionLocal = sessionmaker(bind=self.engine)
        
        # Create tables if they don't exist
        Base.metadata.create_all(bind=self.engine)
        
        logger.info(f"DatabaseLogger initialized with URL: {self.database_url}")
    
    def _get_session(self) -> Session:
        """Get a new database session."""
        return self.SessionLocal()
    
    def log_session_completion(
        self,
        session_id: str,
        metrics: Dict[str, Any],
        status: str,
        error_message: Optional[str] = None
    ) -> None:
        """
        Log completion of an agent execution session.
        
        Args:
            session_id: Unique session identifier
            metrics: Dictionary of session metrics
            status: Completion status ('completed', 'failed', 'terminated')
            error_message: Optional error message if status is 'failed'
        """
        db = self._get_session()
        try:
            session_log = SessionLog(
                session_id=session_id,
                status=status,
                total_tokens=metrics.get('total_tokens', 0),
                total_cost_usd=metrics.get('total_cost_usd', 0.0),
                loops_executed=metrics.get('loops_executed', 0),
                api_calls=metrics.get('api_calls', 0),
                duration_seconds=metrics.get('duration_seconds', 0.0),
                error_message=error_message,
                metadata=metrics
            )
            db.add(session_log)
            db.commit()
            
            logger.info(f"Logged session completion: {session_id} ({status})")
        
        except Exception as e:
            logger.error(f"Failed to log session completion: {e}")
            db.rollback()
        
        finally:
            db.close()
    
    def log_threshold_breach(
        self,
        session_id: str,
        threshold_type: str,
        metrics: Dict[str, Any],
        error_message: str
    ) -> None:
        """
        Log a threshold breach event.
        
        Args:
            session_id: Session identifier
            threshold_type: Type of threshold ('budget' or 'loops')
            metrics: Session metrics at time of breach
            error_message: Error message describing the breach
        """
        db = self._get_session()
        try:
            breach = ThresholdBreach(
                session_id=session_id,
                threshold_type=threshold_type,
                total_tokens=metrics.get('total_tokens', 0),
                total_cost_usd=metrics.get('total_cost_usd', 0.0),
                loops_executed=metrics.get('loops_executed', 0),
                error_message=error_message,
                metadata=metrics
            )
            db.add(breach)
            db.commit()
            
            logger.warning(
                f"Logged threshold breach: {session_id} ({threshold_type})"
            )
        
        except Exception as e:
            logger.error(f"Failed to log threshold breach: {e}")
            db.rollback()
        
        finally:
            db.close()
