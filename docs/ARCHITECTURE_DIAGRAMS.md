# AgentSentry - Visual Architecture

## System Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           USER APPLICATION LAYER                            │
│                                                                             │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  │
│  │   CrewAI     │  │   AutoGen    │  │  LangChain   │  │   Custom     │  │
│  │    Agent     │  │    Agent     │  │    Agent     │  │    Agent     │  │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘  │
│         │                  │                  │                  │          │
└─────────┼──────────────────┼──────────────────┼──────────────────┼──────────┘
          │                  │                  │                  │
          └──────────────────┴──────────────────┴──────────────────┘
                                     │
                                     ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                         AGENTSENTRY LAYER                                   │
│                                                                             │
│  ┌─────────────────────────────────────────────────────────────────────┐  │
│  │                      AGENT RUNNER (Orchestrator)                     │  │
│  │  • Session Management  • Adapter Registry  • Lifecycle Control      │  │
│  └────────────────────────┬──────────────────────────────────────────────┘  │
│                           │                                                 │
│         ┌─────────────────┼─────────────────┐                              │
│         ▼                 ▼                 ▼                              │
│  ┌────────────┐    ┌────────────┐    ┌────────────┐                      │
│  │  CrewAI    │    │  AutoGen   │    │ LangChain  │   FRAMEWORK          │
│  │  Adapter   │    │  Adapter   │    │  Adapter   │   ADAPTERS           │
│  └──────┬─────┘    └──────┬─────┘    └──────┬─────┘                      │
│         │                  │                  │                             │
│         └──────────────────┼──────────────────┘                             │
│                            ▼                                                │
│         ┌──────────────────────────────────────────────┐                   │
│         │        TOKEN GUARDRAIL MIDDLEWARE            │                   │
│         │  ┌────────────┐  ┌───────────┐  ┌─────────┐│                   │
│         │  │   Token    │  │  Budget   │  │  Loop   ││                   │
│         │  │  Tracking  │  │  Control  │  │  Detect ││   MIDDLEWARE       │
│         │  └────────────┘  └───────────┘  └─────────┘│                   │
│         │         Circuit Breaker Pattern             │                   │
│         └──────────────────┬───────────────────────────┘                   │
│                            │                                                │
│         ┌──────────────────┼──────────────────┐                            │
│         ▼                  ▼                  ▼                            │
│  ┌────────────┐    ┌────────────┐    ┌────────────┐                      │
│  │OpenTelemetry│   │ Database   │    │   Logs &   │   OBSERVABILITY      │
│  │  Tracing   │    │  Logger    │    │  Metrics   │                      │
│  └────────────┘    └────────────┘    └────────────┘                      │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
                                     │
          ┌──────────────────────────┼──────────────────────────┐
          ▼                          ▼                          ▼
   ┌────────────┐           ┌────────────┐            ┌────────────┐
   │  OpenAI    │           │ Anthropic  │            │  Others    │
   │    API     │           │    API     │            │    APIs    │
   └────────────┘           └────────────┘            └────────────┘
         LLM PROVIDER LAYER
```

## Token Guardrail Flow

```
┌──────────────────────────────────────────────────────────────────────┐
│                    TOKEN GUARDRAIL WORKFLOW                          │
└──────────────────────────────────────────────────────────────────────┘

    [Agent Starts]
          │
          ▼
    ┌──────────┐
    │ Session  │
    │  Start   │ ◄──── track_execution(session_id)
    └────┬─────┘
         │
         ▼
    ┌──────────┐
    │   LLM    │
    │ API Call │
    └────┬─────┘
         │
         ▼
    ┌──────────┐
    │Intercept │
    │   Call   │ ◄──── intercept_api_call()
    └────┬─────┘
         │
         ├─► Track Tokens
         ├─► Calculate Cost
         ├─► Increment Loop Counter
         │
         ▼
    ┌──────────┐
    │  Check   │
    │Thresholds│
    └────┬─────┘
         │
         ├──► Budget OK? ──► Continue
         │
         ├──► Budget Exceeded? ──┐
         │                       │
         ├──► Loops Exceeded? ───┤
         │                       │
         ▼                       ▼
    ┌──────────┐         ┌──────────┐
    │   Log    │         │  Raise   │
    │ Metrics  │         │Exception │
    └──────────┘         └────┬─────┘
         │                    │
         │                    ├─► Log to Database
         │                    ├─► Send to Telemetry
         │                    ├─► Kill Process
         │                    │
         ▼                    ▼
    [Continue]          [Terminate]
```

## Data Flow Diagram

```
┌────────────────────────────────────────────────────────────────┐
│                      DATA FLOW                                 │
└────────────────────────────────────────────────────────────────┘

User Code
    │
    │ 1. Call runner.run()
    ▼
AgentRunner
    │
    │ 2. Load adapter
    ▼
Framework Adapter
    │
    │ 3. Start tracking
    ▼
TokenGuardrail.track_execution()
    │
    │ 4. Execute agent
    ▼
Agent Execution Loop
    │
    │ 5. Make LLM API call
    ▼
LLM Provider (OpenAI/Anthropic)
    │
    │ 6. Return response with token counts
    ▼
TokenGuardrail.intercept_api_call()
    │
    ├─► 7a. Update session metrics
    │         (tokens, cost, loops)
    │
    ├─► 7b. Check thresholds
    │         (budget, max_loops)
    │
    ├─► 7c. Log to database
    │         (SessionLog, ThresholdBreach)
    │
    └─► 7d. Send to telemetry
              (OpenTelemetry)
    │
    │ 8. Return to agent or raise error
    ▼
Results with Metrics
    │
    │ 9. Return to user
    ▼
User Code
```

## Component Interaction Matrix

```
┌─────────────────┬──────┬────────┬────────┬────────┬──────┐
│                 │Runner│Adapter │Guardrail│Database│Telem │
├─────────────────┼──────┼────────┼─────────┼────────┼──────┤
│ Runner          │  -   │  Uses  │  Uses   │   -    │ Uses │
│ Adapter         │Used By│   -   │  Uses   │   -    │  -   │
│ Guardrail       │Used By│Used By │    -    │  Uses  │ Uses │
│ Database        │  -   │   -    │ Used By │   -    │  -   │
│ Telemetry       │Used By│   -   │ Used By │   -    │  -   │
└─────────────────┴──────┴────────┴─────────┴────────┴──────┘
```

## CLI Command Structure

```
agentsentry
│
├── stack              # Stack management
│   ├── deploy        # Deploy a new stack
│   ├── teardown      # Remove existing stack
│   └── status        # Check stack status
│
├── monitor           # Monitoring & analytics
│   ├── sessions      # View active sessions
│   └── costs         # Cost analytics
│
└── init              # Project initialization
    └── [--framework] # Initialize with framework
```

## Database Schema

```
┌──────────────────────────────────────────────────────────────┐
│                      SESSION_LOGS                            │
├────────────────┬─────────────┬───────────────────────────────┤
│ id             │ INTEGER     │ PRIMARY KEY                   │
│ session_id     │ VARCHAR(255)│ UNIQUE, INDEXED               │
│ status         │ VARCHAR(50) │ completed/failed/terminated   │
│ total_tokens   │ INTEGER     │                               │
│ total_cost_usd │ FLOAT       │                               │
│ loops_executed │ INTEGER     │                               │
│ api_calls      │ INTEGER     │                               │
│ duration_seconds│ FLOAT      │                               │
│ error_message  │ TEXT        │                               │
│ metadata       │ JSON        │                               │
│ created_at     │ DATETIME    │                               │
│ updated_at     │ DATETIME    │                               │
└────────────────┴─────────────┴───────────────────────────────┘

┌──────────────────────────────────────────────────────────────┐
│                   THRESHOLD_BREACHES                         │
├────────────────┬─────────────┬───────────────────────────────┤
│ id             │ INTEGER     │ PRIMARY KEY                   │
│ session_id     │ VARCHAR(255)│ INDEXED                       │
│ threshold_type │ VARCHAR(50) │ budget/loops                  │
│ total_tokens   │ INTEGER     │                               │
│ total_cost_usd │ FLOAT       │                               │
│ loops_executed │ INTEGER     │                               │
│ error_message  │ TEXT        │                               │
│ metadata       │ JSON        │                               │
│ breached_at    │ DATETIME    │                               │
└────────────────┴─────────────┴───────────────────────────────┘
```

## Configuration Hierarchy

```
┌─────────────────────────────────────────────────────┐
│           CONFIGURATION PRECEDENCE                  │
│                (Higher = Higher Priority)           │
└─────────────────────────────────────────────────────┘

    4. Programmatic Overrides (Highest)
         config.set('max_budget_usd', 5.0)
              │
              ▼
    3. Environment Variables
         AGENTSENTRY_MAX_BUDGET_USD=10.0
              │
              ▼
    2. YAML Configuration File
         agentsentry.yaml
              │
              ▼
    1. Default Values (Lowest)
         Config.DEFAULT_CONFIG
```

## Extension Points

```
┌─────────────────────────────────────────────────────┐
│         HOW TO EXTEND AGENTSENTRY                   │
└─────────────────────────────────────────────────────┘

1. NEW FRAMEWORK ADAPTER
   ├─ Inherit from BaseAdapter
   ├─ Implement initialize(), execute(), shutdown()
   └─ Register with runner.register_adapter()

2. CUSTOM MIDDLEWARE
   ├─ Create middleware class
   ├─ Implement context manager
   └─ Integrate with AgentRunner

3. OBSERVABILITY BACKEND
   ├─ Extend TelemetryProvider
   ├─ Add custom exporter
   └─ Configure in agentsentry.yaml

4. DATABASE PROVIDER
   ├─ Implement DatabaseLogger interface
   └─ Configure database_url
```
