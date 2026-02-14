# Getting Started with AgentSentry

Welcome to AgentSentry! This guide will help you get up and running in less than 10 minutes.

## Prerequisites

- Python 3.9 or higher
- pip (Python package manager)
- Basic understanding of AI agents

## Installation

### Option 1: Install from PyPI (when released)

```bash
# Core package
pip install agentsentry

# With framework support
pip install agentsentry[crewai]     # For CrewAI
pip install agentsentry[langchain]  # For LangChain
pip install agentsentry[autogen]    # For AutoGen
```

### Option 2: Install from Source (Current)

```bash
# Clone the repository
git clone https://github.com/nitindme/agentsentry.git
cd agentsentry

# Install in development mode
pip install -e .

# Install with framework support
pip install -e ".[crewai]"
```

## Quick Start Tutorial

### Step 1: Initialize Your Project

```bash
agentsentry init --framework crewai --dir ./my-agent-project
cd my-agent-project
```

This creates:
- `agentsentry.yaml` - Configuration file
- `.env.template` - Environment variables template
- `example_agent.py` - Sample integration code

### Step 2: Configure Your Environment

Copy the template and add your API keys:

```bash
cp .env.template .env
```

Edit `.env`:

```bash
# API Keys
OPENAI_API_KEY=sk-your-key-here
ANTHROPIC_API_KEY=your-key-here

# AgentSentry Settings
AGENTSENTRY_MAX_BUDGET_USD=5.0
AGENTSENTRY_MAX_LOOPS=20
AGENTSENTRY_DATABASE_URL=sqlite:///agentsentry.db
```

### Step 3: Configure Budget Limits

Edit `agentsentry.yaml`:

```yaml
# Cost Controls
max_budget_usd: 5.0    # Kill agent if cost exceeds $5
max_loops: 20          # Kill agent after 20 iterations

# Database (SQLite for development)
database_url: "sqlite:///agentsentry.db"
enable_db_logging: true

# Logging
log_level: "INFO"
```

### Step 4: Run Your First Protected Agent

Create `my_agent.py`:

```python
from agentsentry import AgentRunner, Config
from agentsentry.adapters.crewai import CrewAIAdapter

# Load configuration
config = Config.from_file('agentsentry.yaml')

# Initialize runner
runner = AgentRunner(config=config)
runner.register_adapter('crewai', CrewAIAdapter)

# Define your agent
agent_config = {
    'name': 'hello-agent',
    'task': 'Say hello and summarize AgentSentry features',
    'model': 'gpt-3.5-turbo'
}

try:
    # Run with protection
    result = runner.run('crewai', agent_config)
    
    # Display results
    print(f"✅ Success!")
    print(f"Cost: ${result['metrics']['total_cost_usd']:.4f}")
    print(f"Tokens: {result['metrics']['total_tokens']}")
    
except Exception as e:
    print(f"❌ Error: {e}")

finally:
    runner.shutdown()
```

Run it:

```bash
python my_agent.py
```

### Step 5: Monitor Execution

View active sessions:

```bash
agentsentry monitor sessions
```

Check costs:

```bash
agentsentry monitor costs --period 24h
```

## Common Use Cases

### Use Case 1: Protecting an Expensive Agent

**Problem**: Your agent uses GPT-4 and can rack up costs quickly.

**Solution**:

```python
config = Config({
    'max_budget_usd': 2.0,  # Hard limit at $2
    'max_loops': 10          # Stop after 10 iterations
})

runner = AgentRunner(config=config)
```

### Use Case 2: Tracking Costs Per Project

**Problem**: You need to allocate costs across multiple projects.

**Solution**: Use session IDs tied to projects:

```python
result = runner.run(
    framework='crewai',
    agent_config=agent_config,
    session_id=f'project-{project_id}-{timestamp}'
)
```

Query database later:

```sql
SELECT session_id, total_cost_usd 
FROM session_logs 
WHERE session_id LIKE 'project-123%'
```

### Use Case 3: Preventing Infinite Loops

**Problem**: Your agent gets stuck in a loop and never terminates.

**Solution**:

```python
config = Config({
    'max_loops': 15  # Force termination after 15 loops
})

try:
    result = runner.run('crewai', agent_config)
except BudgetExceededError as e:
    if e.threshold_type == 'loops':
        print("Agent hit loop limit - possible infinite loop detected!")
```

### Use Case 4: Custom Integration (Non-Standard Framework)

**Problem**: You're using a framework that AgentSentry doesn't support yet.

**Solution**: Use `TokenGuardrail` directly:

```python
from agentsentry.middleware import TokenGuardrail, BudgetExceededError

guardrail = TokenGuardrail(config={'max_budget_usd': 5.0})

session_id = 'custom-session'

with guardrail.track_execution(session_id):
    # Your agent code
    for step in agent_steps:
        response = your_llm_call(step)
        
        # Track the call
        guardrail.intercept_api_call(
            session_id=session_id,
            model='gpt-4',
            prompt_tokens=response.usage.prompt_tokens,
            completion_tokens=response.usage.completion_tokens,
            is_loop_iteration=True
        )
```

## Understanding the Output

When your agent completes, you'll see metrics like:

```
✅ EXECUTION COMPLETED SUCCESSFULLY!

============================================================
📊 Execution Metrics:
============================================================
Session ID:       session-abc123
Status:           success

Cost Breakdown:
  Total Cost:     $0.0845
  Total Tokens:   2,450
  Prompt Tokens:  1,500
  Completion:     950

Execution Stats:
  API Calls:      12
  Loops:          8
  Duration:       15.34s

Budget Status:
  Budget:         $5.00
  Spent:          $0.0845 (1.7%)
  Remaining:      $4.9155
============================================================
```

### Key Metrics Explained

- **Total Cost**: USD spent on LLM API calls
- **Total Tokens**: Combined prompt + completion tokens
- **API Calls**: Number of calls to LLM providers
- **Loops**: Agent iterations (important for loop detection)
- **Budget Status**: How much of your budget was used

## Troubleshooting

### Error: "Budget exceeded"

```
⚠️  CIRCUIT BREAKER TRIGGERED!
Threshold Type:   BUDGET
Message:          Budget exceeded: $5.02 >= $5.00
```

**Solution**: This is working as intended! Your agent hit the budget limit. To continue:
1. Increase `max_budget_usd` in config
2. Optimize your agent to use fewer tokens
3. Use a cheaper model (e.g., gpt-3.5-turbo instead of gpt-4)

### Error: "Loop threshold exceeded"

```
⚠️  CIRCUIT BREAKER TRIGGERED!
Threshold Type:   LOOPS
Message:          Loop threshold exceeded: 50 >= 50 iterations
```

**Solution**: Your agent may be stuck in an infinite loop. To debug:
1. Review agent logs to see what it was doing
2. Check threshold breach in database: `SELECT * FROM threshold_breaches`
3. Adjust agent logic to prevent loops
4. Increase `max_loops` if legitimate behavior

### Database Connection Issues

If you see database errors, check:

```yaml
# For SQLite (development)
database_url: "sqlite:///agentsentry.db"

# For PostgreSQL (production)
database_url: "postgresql://user:password@localhost:5432/agentsentry"
```

Make sure the database exists and is accessible.

## Next Steps

Now that you have AgentSentry running:

1. **Integrate with Your Agent**: Modify your existing agent code to use AgentSentry
2. **Set Production Limits**: Configure appropriate budgets for production
3. **Enable Telemetry**: Set up OpenTelemetry for monitoring
4. **Review Logs**: Check database logs to understand agent behavior
5. **Contribute**: Build an adapter for a new framework!

## Learning Resources

- **Examples**: See `examples/` directory for complete working code
- **Architecture**: Read `ARCHITECTURE.md` for technical details
- **API Docs**: Check docstrings in source code
- **Contributing**: See `CONTRIBUTING.md` to add features

## Getting Help

- **GitHub Issues**: Report bugs or ask questions
- **Documentation**: Read the full docs at `docs/`
- **Community**: Join our Discord (link coming soon)
- **Email**: contact@agentsentry.dev

## Best Practices

### ✅ DO

- Set conservative budget limits initially
- Use session IDs that are meaningful (e.g., include project, user, date)
- Enable database logging for audit trails
- Monitor costs regularly
- Test with cheap models (gpt-3.5-turbo) before using expensive ones (gpt-4)

### ❌ DON'T

- Set `max_budget_usd` to 0 (will fail immediately)
- Disable all protections in production
- Ignore threshold breach logs
- Use the same session ID for different executions
- Run without any budget limits

## Production Checklist

Before deploying to production:

- [ ] Set appropriate `max_budget_usd` for your use case
- [ ] Configure `max_loops` based on agent complexity
- [ ] Use PostgreSQL instead of SQLite
- [ ] Enable database logging (`enable_db_logging: true`)
- [ ] Set up OpenTelemetry for monitoring
- [ ] Configure proper logging (`log_level: INFO` or `WARNING`)
- [ ] Test with sample workloads
- [ ] Set up alerts for threshold breaches
- [ ] Review and optimize agent prompts
- [ ] Have a plan for handling `BudgetExceededError`

---

**Congratulations!** 🎉 You're now ready to deploy AI agents safely with AgentSentry.

For more advanced usage, see the [full documentation](../README.md) or explore the [examples](../examples/).
