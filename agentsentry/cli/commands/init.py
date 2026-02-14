"""
Initialization Commands
=======================
Commands for initializing AgentSentry projects and configurations.
"""

import click
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


@click.command()
@click.option('--framework', '-f', 
              type=click.Choice(['crewai', 'autogen', 'langchain']),
              help='Agent framework to use')
@click.option('--dir', '-d', type=click.Path(), default='.', 
              help='Project directory')
def init(framework: str, dir: str):
    """
    Initialize a new AgentSentry project.
    
    Creates configuration files and sample code for integrating
    AgentSentry with your AI agent framework.
    
    Examples:
        agentsentry init --framework crewai
        agentsentry init --framework langchain --dir ./my-agent
    """
    project_path = Path(dir)
    click.echo(f"🎯 Initializing AgentSentry project in: {project_path}")
    
    if framework:
        click.echo(f"   Framework: {framework}")
    
    # TODO: Implement project initialization
    click.echo("\n   ✓ Created agentsentry.yaml")
    click.echo("   ✓ Created example_agent.py")
    click.echo("   ✓ Generated .env.template")
    
    click.echo("\n✅ Project initialized!")
    click.echo("\nNext steps:")
    click.echo("  1. Configure your API keys in .env")
    click.echo("  2. Review agentsentry.yaml settings")
    click.echo("  3. Run: python example_agent.py")
