"""
AgentSentry Adapters
====================
Framework-specific adapters for integrating AI agent frameworks with AgentSentry.

Each adapter implements the BaseAdapter interface to provide standardized
lifecycle management, observability, and cost controls.
"""

from typing import List, Type
from agentsentry.core.base_adapter import BaseAdapter

# Import adapters
try:
    from agentsentry.adapters.crewai import CrewAIAdapter
except ImportError:
    CrewAIAdapter = None

try:
    from agentsentry.adapters.autogen import AutoGenAdapter
except ImportError:
    AutoGenAdapter = None

try:
    from agentsentry.adapters.langchain import LangChainAdapter
except ImportError:
    LangChainAdapter = None

__all__ = [
    'BaseAdapter',
    'CrewAIAdapter',
    'AutoGenAdapter', 
    'LangChainAdapter',
    'get_available_adapters'
]


def get_available_adapters() -> List[str]:
    """Return list of available adapter names."""
    adapters = []
    if CrewAIAdapter is not None:
        adapters.append('crewai')
    if AutoGenAdapter is not None:
        adapters.append('autogen')
    if LangChainAdapter is not None:
        adapters.append('langchain')
    return adapters
