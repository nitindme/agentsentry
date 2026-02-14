"""
Token Guardrail Middleware
===========================
Circuit breaker implementation for controlling AI agent token usage and costs.

Prevents runaway agents from consuming excessive API credits through
budget enforcement and loop detection.
"""

import time
from contextlib import contextmanager
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, Optional
from decimal import Decimal
import logging

from agentsentry.observability.tracking import ExecutionTracker
from agentsentry.persistence.database import DatabaseLogger


logger = logging.getLogger(__name__)


class BudgetExceededError(Exception):
    """
    Raised when an agent exceeds its configured budget or loop threshold.
    
    Attributes:
        session_id: Unique identifier for the execution session
        total_cost: Total cost incurred in USD
        total_tokens: Total tokens consumed
        loops_executed: Number of loops/iterations executed
        threshold_type: Type of threshold exceeded ('budget' or 'loops')
    """
    
    def __init__(
        self,
        message: str,
        session_id: str,
        total_cost: Decimal,
        total_tokens: int,
        loops_executed: int,
        threshold_type: str
    ):
        super().__init__(message)
        self.session_id = session_id
        self.total_cost = total_cost
        self.total_tokens = total_tokens
        self.loops_executed = loops_executed
        self.threshold_type = threshold_type


@dataclass
class SessionMetrics:
    """Tracks metrics for a single agent execution session."""
    
    session_id: str
    start_time: float = field(default_factory=time.time)
    total_tokens: int = 0
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_cost: Decimal = field(default_factory=lambda: Decimal('0.00'))
    loops_executed: int = 0
    api_calls: int = 0
    last_call_time: float = field(default_factory=time.time)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert metrics to dictionary format."""
        return {
            'session_id': self.session_id,
            'start_time': datetime.fromtimestamp(self.start_time).isoformat(),
            'duration_seconds': time.time() - self.start_time,
            'total_tokens': self.total_tokens,
            'prompt_tokens': self.prompt_tokens,
            'completion_tokens': self.completion_tokens,
            'total_cost_usd': float(self.total_cost),
            'loops_executed': self.loops_executed,
            'api_calls': self.api_calls,
        }


class TokenGuardrail:
    """
    Middleware for intercepting LLM API calls and enforcing budget/loop constraints.
    
    This class implements the Circuit Breaker pattern to prevent runaway agents
    from consuming excessive resources. It tracks token usage, costs, and loop
    iterations, terminating execution when thresholds are exceeded.
    
    Args:
        config: Configuration dictionary containing:
            - max_budget_usd: Maximum budget in USD (default: 10.0)
            - max_loops: Maximum number of loops/iterations (default: 50)
            - enable_db_logging: Whether to log to database (default: True)
            - pricing: Custom pricing per model (optional)
    
    Example:
        >>> guardrail = TokenGuardrail(config={'max_budget_usd': 5.0, 'max_loops': 20})
        >>> with guardrail.track_execution(session_id='session-123'):
        ...     result = agent.run()
    """
    
    # Default pricing per 1K tokens (USD)
    DEFAULT_PRICING = {
        'gpt-4': {'prompt': 0.03, 'completion': 0.06},
        'gpt-4-turbo': {'prompt': 0.01, 'completion': 0.03},
        'gpt-3.5-turbo': {'prompt': 0.0015, 'completion': 0.002},
        'claude-3-opus': {'prompt': 0.015, 'completion': 0.075},
        'claude-3-sonnet': {'prompt': 0.003, 'completion': 0.015},
        'claude-3-haiku': {'prompt': 0.00025, 'completion': 0.00125},
    }
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.max_budget_usd = Decimal(str(self.config.get('max_budget_usd', 10.0)))
        self.max_loops = self.config.get('max_loops', 50)
        self.enable_db_logging = self.config.get('enable_db_logging', True)
        
        # Custom pricing or defaults
        self.pricing = self.config.get('pricing', self.DEFAULT_PRICING)
        
        # Active sessions
        self._sessions: Dict[str, SessionMetrics] = {}
        
        # Initialize dependencies
        self.tracker = ExecutionTracker()
        if self.enable_db_logging:
            self.db_logger = DatabaseLogger()
        else:
            self.db_logger = None
        
        logger.info(
            f"TokenGuardrail initialized: max_budget=${self.max_budget_usd}, "
            f"max_loops={self.max_loops}"
        )
    
    def calculate_cost(
        self,
        model: str,
        prompt_tokens: int,
        completion_tokens: int
    ) -> Decimal:
        """
        Calculate the cost of an API call based on token usage.
        
        Args:
            model: Model identifier (e.g., 'gpt-4', 'claude-3-sonnet')
            prompt_tokens: Number of prompt tokens
            completion_tokens: Number of completion tokens
            
        Returns:
            Total cost in USD as Decimal
        """
        pricing = self.pricing.get(model)
        if not pricing:
            logger.warning(f"No pricing found for model '{model}', using default")
            pricing = {'prompt': 0.01, 'completion': 0.03}
        
        prompt_cost = Decimal(str(prompt_tokens)) * Decimal(str(pricing['prompt'])) / 1000
        completion_cost = Decimal(str(completion_tokens)) * Decimal(str(pricing['completion'])) / 1000
        
        return prompt_cost + completion_cost
    
    def intercept_api_call(
        self,
        session_id: str,
        model: str,
        prompt_tokens: int,
        completion_tokens: int,
        is_loop_iteration: bool = False
    ) -> None:
        """
        Intercept and track an LLM API call.
        
        This method should be called after each API call to update metrics
        and check thresholds.
        
        Args:
            session_id: Unique session identifier
            model: Model used for the API call
            prompt_tokens: Tokens in the prompt
            completion_tokens: Tokens in the completion
            is_loop_iteration: Whether this call represents a new loop iteration
            
        Raises:
            BudgetExceededError: If budget or loop threshold is exceeded
        """
        if session_id not in self._sessions:
            self._sessions[session_id] = SessionMetrics(session_id=session_id)
        
        metrics = self._sessions[session_id]
        
        # Update token counts
        metrics.prompt_tokens += prompt_tokens
        metrics.completion_tokens += completion_tokens
        metrics.total_tokens += (prompt_tokens + completion_tokens)
        metrics.api_calls += 1
        
        # Calculate and update cost
        call_cost = self.calculate_cost(model, prompt_tokens, completion_tokens)
        metrics.total_cost += call_cost
        
        # Update loop counter
        if is_loop_iteration:
            metrics.loops_executed += 1
        
        metrics.last_call_time = time.time()
        
        # Log to observability
        self.tracker.track_api_call(
            session_id=session_id,
            model=model,
            tokens=prompt_tokens + completion_tokens,
            cost=float(call_cost)
        )
        
        logger.debug(
            f"API call tracked: session={session_id}, model={model}, "
            f"tokens={prompt_tokens + completion_tokens}, cost=${call_cost:.4f}"
        )
        
        # Check thresholds
        self._check_thresholds(session_id)
    
    def _check_thresholds(self, session_id: str) -> None:
        """
        Check if any thresholds have been exceeded for the given session.
        
        Args:
            session_id: Session to check
            
        Raises:
            BudgetExceededError: If a threshold is exceeded
        """
        metrics = self._sessions[session_id]
        
        # Check budget threshold
        if metrics.total_cost >= self.max_budget_usd:
            error = BudgetExceededError(
                message=(
                    f"Budget exceeded: ${metrics.total_cost:.2f} >= "
                    f"${self.max_budget_usd:.2f}"
                ),
                session_id=session_id,
                total_cost=metrics.total_cost,
                total_tokens=metrics.total_tokens,
                loops_executed=metrics.loops_executed,
                threshold_type='budget'
            )
            self._handle_threshold_breach(error, metrics)
            raise error
        
        # Check loop threshold
        if metrics.loops_executed >= self.max_loops:
            error = BudgetExceededError(
                message=(
                    f"Loop threshold exceeded: {metrics.loops_executed} >= "
                    f"{self.max_loops} iterations"
                ),
                session_id=session_id,
                total_cost=metrics.total_cost,
                total_tokens=metrics.total_tokens,
                loops_executed=metrics.loops_executed,
                threshold_type='loops'
            )
            self._handle_threshold_breach(error, metrics)
            raise error
    
    def _handle_threshold_breach(
        self,
        error: BudgetExceededError,
        metrics: SessionMetrics
    ) -> None:
        """
        Handle a threshold breach by logging and cleanup.
        
        Args:
            error: The exception that will be raised
            metrics: Session metrics at time of breach
        """
        logger.error(
            f"Threshold breach: {error.threshold_type} - {error.message}"
        )
        
        # Log to database if enabled
        if self.db_logger:
            self.db_logger.log_threshold_breach(
                session_id=metrics.session_id,
                threshold_type=error.threshold_type,
                metrics=metrics.to_dict(),
                error_message=str(error)
            )
        
        # Track in observability
        self.tracker.track_threshold_breach(
            session_id=metrics.session_id,
            threshold_type=error.threshold_type,
            metrics=metrics.to_dict()
        )
    
    @contextmanager
    def track_execution(self, session_id: str):
        """
        Context manager for tracking an agent execution session.
        
        Args:
            session_id: Unique identifier for the session
            
        Yields:
            SessionMetrics object for the session
            
        Example:
            >>> with guardrail.track_execution('session-123') as metrics:
            ...     # Execute agent code
            ...     guardrail.intercept_api_call('session-123', 'gpt-4', 100, 50)
        """
        # Initialize session
        if session_id not in self._sessions:
            self._sessions[session_id] = SessionMetrics(session_id=session_id)
        
        metrics = self._sessions[session_id]
        logger.info(f"Started tracking session: {session_id}")
        
        try:
            yield metrics
            
            # Log successful completion
            logger.info(
                f"Session completed: {session_id} - "
                f"Cost: ${metrics.total_cost:.4f}, "
                f"Tokens: {metrics.total_tokens}, "
                f"Loops: {metrics.loops_executed}"
            )
            
            if self.db_logger:
                self.db_logger.log_session_completion(
                    session_id=session_id,
                    metrics=metrics.to_dict(),
                    status='completed'
                )
        
        except BudgetExceededError:
            # Already logged in _handle_threshold_breach
            raise
        
        except Exception as e:
            logger.error(f"Session failed: {session_id} - {str(e)}")
            
            if self.db_logger:
                self.db_logger.log_session_completion(
                    session_id=session_id,
                    metrics=metrics.to_dict(),
                    status='failed',
                    error_message=str(e)
                )
            raise
        
        finally:
            # Cleanup session after completion
            if session_id in self._sessions:
                del self._sessions[session_id]
    
    def get_session_metrics(self, session_id: str) -> Optional[Dict[str, Any]]:
        """
        Get current metrics for an active session.
        
        Args:
            session_id: Session identifier
            
        Returns:
            Dictionary of metrics or None if session not found
        """
        metrics = self._sessions.get(session_id)
        return metrics.to_dict() if metrics else None
