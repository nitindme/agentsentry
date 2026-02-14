"""
Configuration Management
========================
Central configuration management for AgentSentry.

Handles loading configuration from files, environment variables,
and programmatic sources.
"""

import os
import yaml
from typing import Any, Dict, Optional
from pathlib import Path
import logging

logger = logging.getLogger(__name__)


class Config:
    """
    Configuration manager for AgentSentry.
    
    Supports loading from YAML files, environment variables, and
    direct dictionary initialization.
    
    Example:
        >>> config = Config.from_file('agentsentry.yaml')
        >>> config = Config.from_env()
        >>> config = Config({'max_budget_usd': 10.0})
    """
    
    DEFAULT_CONFIG = {
        'max_budget_usd': 10.0,
        'max_loops': 50,
        'enable_db_logging': True,
        'database_url': 'sqlite:///agentsentry.db',
        'log_level': 'INFO',
        'telemetry': {
            'enabled': True,
            'service_name': 'agentsentry',
        }
    }
    
    def __init__(self, config_dict: Optional[Dict[str, Any]] = None):
        """
        Initialize configuration.
        
        Args:
            config_dict: Optional configuration dictionary. If None, uses defaults.
        """
        self.config = self.DEFAULT_CONFIG.copy()
        if config_dict:
            self.config.update(config_dict)
        
        self._apply_env_overrides()
        logger.info("Configuration initialized")
    
    @classmethod
    def from_file(cls, config_path: str) -> 'Config':
        """
        Load configuration from a YAML file.
        
        Args:
            config_path: Path to the YAML configuration file
            
        Returns:
            Config instance
            
        Raises:
            FileNotFoundError: If configuration file doesn't exist
            yaml.YAMLError: If file is not valid YAML
        """
        path = Path(config_path)
        if not path.exists():
            raise FileNotFoundError(f"Configuration file not found: {config_path}")
        
        with open(path, 'r') as f:
            config_dict = yaml.safe_load(f)
        
        logger.info(f"Loaded configuration from: {config_path}")
        return cls(config_dict)
    
    @classmethod
    def from_env(cls) -> 'Config':
        """
        Create configuration from environment variables.
        
        Environment variables should be prefixed with AGENTSENTRY_
        
        Returns:
            Config instance
        """
        config_dict = {}
        
        # Map environment variables to config keys
        env_mappings = {
            'AGENTSENTRY_MAX_BUDGET_USD': ('max_budget_usd', float),
            'AGENTSENTRY_MAX_LOOPS': ('max_loops', int),
            'AGENTSENTRY_DATABASE_URL': ('database_url', str),
            'AGENTSENTRY_LOG_LEVEL': ('log_level', str),
        }
        
        for env_var, (config_key, type_func) in env_mappings.items():
            value = os.getenv(env_var)
            if value is not None:
                config_dict[config_key] = type_func(value)
        
        return cls(config_dict)
    
    def _apply_env_overrides(self) -> None:
        """Apply environment variable overrides to configuration."""
        if os.getenv('AGENTSENTRY_MAX_BUDGET_USD'):
            self.config['max_budget_usd'] = float(os.getenv('AGENTSENTRY_MAX_BUDGET_USD'))
        
        if os.getenv('AGENTSENTRY_MAX_LOOPS'):
            self.config['max_loops'] = int(os.getenv('AGENTSENTRY_MAX_LOOPS'))
        
        if os.getenv('AGENTSENTRY_DATABASE_URL'):
            self.config['database_url'] = os.getenv('AGENTSENTRY_DATABASE_URL')
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        Get a configuration value.
        
        Args:
            key: Configuration key (supports dot notation, e.g., 'telemetry.enabled')
            default: Default value if key not found
            
        Returns:
            Configuration value or default
        """
        keys = key.split('.')
        value = self.config
        
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
                if value is None:
                    return default
            else:
                return default
        
        return value
    
    def set(self, key: str, value: Any) -> None:
        """
        Set a configuration value.
        
        Args:
            key: Configuration key
            value: Value to set
        """
        self.config[key] = value
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Get configuration as dictionary.
        
        Returns:
            Configuration dictionary
        """
        return self.config.copy()
