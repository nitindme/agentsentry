"""
Agent Runner
============
Core orchestration engine for managing agent lifecycles.

The AgentRunner coordinates execution across different frameworks,
applying middleware, tracking metrics, and enforcing policies.
"""

import logging
from typing import Any, Dict, Optional, Type
from uuid import uuid4

from agentsentry.core.base_adapter import BaseAdapter
from agentsentry.core.config import Config
from agentsentry.middleware.token_guardrail import TokenGuardrail, BudgetExceededError
from agentsentry.observability.telemetry import TelemetryProvider

logger = logging.getLogger(__name__)


class AgentRunner:
    """
    Orchestrates agent execution with observability and cost controls.
    
    The AgentRunner is the central component that:
    1. Loads and manages framework adapters
    2. Applies middleware (token guardrails, logging, etc.)
    3. Tracks execution metrics
    4. Enforces policies and limits
    
    Example:
        >>> config = Config({'max_budget_usd': 5.0})
        >>> runner = AgentRunner(config=config)
        >>> runner.register_adapter('crewai', CrewAIAdapter)
        >>> result = runner.run('crewai', agent_config)
    """
    
    def __init__(self, config: Optional[Config] = None):
        """
        Initialize the AgentRunner.
        
        Args:
            config: Optional Config instance. If None, uses defaults.
        """
        self.config = config or Config()
        self.adapters: Dict[str, Type[BaseAdapter]] = {}
        self.active_sessions: Dict[str, BaseAdapter] = {}
        
        # Initialize middleware
        self.guardrail = TokenGuardrail(config=self.config.to_dict())
        
        # Initialize telemetry
        self.telemetry = TelemetryProvider(
            service_name=self.config.get('telemetry.service_name', 'agentsentry')
        )
        
        logger.info("AgentRunner initialized")
    
    def register_adapter(
        self,
        framework_name: str,
        adapter_class: Type[BaseAdapter]
    ) -> None:
        """
        Register a framework adapter.
        
        Args:
            framework_name: Name to identify the framework (e.g., 'crewai')
            adapter_class: Adapter class (must inherit from BaseAdapter)
            
        Raises:
            TypeError: If adapter_class doesn't inherit from BaseAdapter
        """
        if not issubclass(adapter_class, BaseAdapter):
            raise TypeError(
                f"Adapter must inherit from BaseAdapter, got {adapter_class}"
            )
        
        self.adapters[framework_name] = adapter_class
        logger.info(f"Registered adapter: {framework_name}")
    
    def run(
        self,
        framework: str,
        agent_config: Dict[str, Any],
        session_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Run an agent with the specified framework.
        
        Args:
            framework: Framework name (must be registered)
            agent_config: Configuration for the agent
            session_id: Optional session ID. If None, generates a UUID.
            
        Returns:
            Dictionary containing execution results and metrics
            
        Raises:
            ValueError: If framework is not registered
            BudgetExceededError: If budget or loop limits are exceeded
        """
        # Validate framework
        if framework not in self.adapters:
            raise ValueError(
                f"Framework '{framework}' not registered. "
                f"Available: {list(self.adapters.keys())}"
            )
        
        # Generate or use provided session ID
        session_id = session_id or f"session-{uuid4()}"
        agent_config['session_id'] = session_id
        
        logger.info(f"Starting execution: framework={framework}, session={session_id}")
        
        # Initialize adapter
        adapter_class = self.adapters[framework]
        adapter = adapter_class(config=self.config.to_dict())
        adapter.initialize()
        
        self.active_sessions[session_id] = adapter
        
        try:
            # Execute with guardrails
            with self.guardrail.track_execution(session_id=session_id):
                result = adapter.execute(agent_config)
            
            # Add metrics to result
            metrics = self.guardrail.get_session_metrics(session_id)
            result['metrics'] = metrics
            result['session_id'] = session_id
            
            logger.info(f"Execution completed: session={session_id}")
            return result
        
        except BudgetExceededError as e:
            logger.error(f"Budget exceeded: {e.message}")
            raise
        
        except Exception as e:
            logger.error(f"Execution failed: session={session_id} - {str(e)}")
            raise
        
        finally:
            # Cleanup
            adapter.shutdown()
            if session_id in self.active_sessions:
                del self.active_sessions[session_id]
    
    def get_active_sessions(self) -> Dict[str, Dict[str, Any]]:
        """
        Get information about currently active sessions.
        
        Returns:
            Dictionary mapping session IDs to session information
        """
        return {
            session_id: self.guardrail.get_session_metrics(session_id)
            for session_id in self.active_sessions.keys()
        }
    
    def shutdown(self) -> None:
        """Shutdown the runner and cleanup all resources."""
        logger.info("Shutting down AgentRunner")
        
        # Shutdown all active sessions
        for session_id, adapter in list(self.active_sessions.items()):
            try:
                adapter.shutdown()
            except Exception as e:
                logger.error(f"Error shutting down session {session_id}: {e}")
        
        self.active_sessions.clear()
        logger.info("AgentRunner shutdown complete")
