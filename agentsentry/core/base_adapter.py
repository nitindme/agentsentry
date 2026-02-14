"""
Base Adapter Interface
======================
Abstract base class that all framework adapters must implement.

This provides a standardized interface for integrating various AI agent
frameworks (CrewAI, AutoGen, LangChain) with AgentSentry infrastructure.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional
import logging


class BaseAdapter(ABC):
    """
    Abstract base class for framework adapters.
    
    All framework-specific adapters must inherit from this class and
    implement the required methods for lifecycle management.
    
    Attributes:
        framework_name: Name of the framework (e.g., 'crewai', 'autogen')
        config: Configuration dictionary for the adapter
        logger: Logger instance for the adapter
    """
    
    def __init__(self, framework_name: str, config: Optional[Dict[str, Any]] = None):
        """
        Initialize the base adapter.
        
        Args:
            framework_name: Name of the framework this adapter supports
            config: Optional configuration dictionary
        """
        self.framework_name = framework_name
        self.config = config or {}
        self.logger = logging.getLogger(f"agentsentry.adapter.{framework_name}")
        self.logger.info(f"Initialized {framework_name} adapter")
    
    @abstractmethod
    def initialize(self) -> None:
        """
        Initialize the adapter and its dependencies.
        
        This method should set up any required connections, load configurations,
        and prepare the adapter for execution.
        """
        pass
    
    @abstractmethod
    def execute(self, agent_config: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute an agent with the given configuration.
        
        Args:
            agent_config: Configuration for the agent execution
            
        Returns:
            Dictionary containing execution results and metadata
        """
        pass
    
    @abstractmethod
    def shutdown(self) -> None:
        """
        Clean shutdown of the adapter.
        
        This method should release resources, close connections, and
        perform any necessary cleanup.
        """
        pass
    
    def validate_config(self, config: Dict[str, Any]) -> bool:
        """
        Validate agent configuration before execution.
        
        Args:
            config: Configuration to validate
            
        Returns:
            True if configuration is valid, False otherwise
        """
        # Basic validation - can be overridden by specific adapters
        required_keys = ['name', 'session_id']
        return all(key in config for key in required_keys)
