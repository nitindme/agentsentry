"""
CLI Main Entry Point
====================
Primary CLI application using Click framework.
"""

import click
import logging
from typing import Optional

from agentsentry.cli.commands.stack import stack
from agentsentry.cli.commands.monitor import monitor
from agentsentry.cli.commands.init import init


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)


@click.group()
@click.version_option(version='0.1.0')
@click.option('--debug', is_flag=True, help='Enable debug logging')
def cli(debug: bool):
    """
    AgentSentry - Production Infrastructure for AI Agents
    
    Provides deployment, monitoring, and cost control tools for AI agent workloads.
    """
    if debug:
        logging.getLogger().setLevel(logging.DEBUG)
        click.echo("Debug logging enabled")


# Register command groups
cli.add_command(stack)
cli.add_command(monitor)
cli.add_command(init)


if __name__ == '__main__':
    cli()
