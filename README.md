# CPIT Support System with SAP AI Core

Multi-agent support system using Microsoft Agent Framework and SAP AI Core.

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    CPIT Support System                       │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
                 ┌──────────────────┐
                 │  Primary Agent   │
                 │  (SAP AI Core)   │
                 └────────┬─────────┘
                          │
                          │ Can't resolve?
                          ▼
                 ┌──────────────────┐
                 │ Escalation Agent │
                 │  (SAP AI Core)   │
                 └────────┬─────────┘
                          │
                ┌─────────┴─────────┐
                ▼                   ▼
         ┌──────────┐        ┌──────────┐
         │ Log File │        │  Notify  │
         │escalations.json│  │ Manager  │
         └──────────┘        └──────────┘
```

## Project Structure

```
Hackathon/
├── primary_agent/
│   ├── __init__.py
│   └── agent.py          # Primary support agent
├── escalation_agent/
│   ├── __init__.py
│   └── agent.py          # Escalation manager agent
├── sap_genai_client.py   # SAP AI Core connection
├── support_workflow.py   # Workflow definition
├── main.py              # Entry point
├── .env                 # Configuration
└── requirements_sap.txt # Dependencies
```

## Setup

### 1. Install Dependencies

```bash
source venv/bin/activate
pip install -r requirements_sap.txt
```

### 2. Configure SAP AI Core

Edit `.env` file:

```bash
# SAP AI Core Configuration
AICORE_RESOURCE_GROUP=default
AICORE_SCENARIO_ID=foundation-models
AICORE_DEPLOYMENT_NAME=your-deployment-name
AICORE_API_VERSION=2023-05-15

# Manager Email for Escalations
MANAGER_EMAIL=manager@cpit.com
```

### 3. Run the Application

```bash
python3 main.py
```

The DevUI will open at: **http://localhost:8090**

## Usage

### Primary Agent
- Handles technical support queries
- Analyzes code and suggests fixes
- Provides best practices
- Attempts to resolve issues

### Escalation Flow
When the primary agent cannot resolve an issue, it transfers to the escalation agent which:
1. **Analyzes** the entire conversation
2. **Summarizes** the issue professionally
3. **Generates** a ticket ID
4. **Logs** to `escalations.json`
5. **Notifies** the manager (console output)

### Example Conversation

```
User: I can't connect to SAP HANA database

Primary Agent: Let me help you troubleshoot...
[tries solutions]

Primary Agent: I need to escalate this to a manager
[transfers to Escalation Agent]

Escalation Agent: 
✅ Issue Escalated Successfully

Ticket Reference: ESC-20251121HHMMSS
Your issue has been escalated to our support team.
A manager will review within 2-4 hours.
```

## Escalation Log

All escalations are saved to `escalations.json`:

```json
[
  {
    "ticket_id": "ESC-20251121143022",
    "timestamp": "2025-11-21T14:30:22",
    "priority": "high",
    "category": "infrastructure",
    "summary": "Database connection failure...",
    "status": "pending",
    "manager_email": "manager@cpit.com"
  }
]
```

## Key Features

✅ **SAP AI Core Powered** - All agents use SAP AI Core for intelligence  
✅ **Multi-Agent Workflow** - Seamless handoff between agents  
✅ **Automatic Escalation** - Smart escalation when needed  
✅ **Conversation Context** - Full context maintained  
✅ **Professional Summaries** - AI-generated escalation reports  
✅ **DevUI Interface** - Visual workflow interface  

## Agent Capabilities

### Primary Agent
- Code analysis and debugging
- Architecture recommendations
- Best practices guidance
- Solution suggestions
- Determines when to escalate

### Escalation Agent
- Conversation summarization
- Priority assessment
- Category classification
- Ticket generation
- Manager notification

## Production Deployment

For production, integrate with:
- **SAP Alert Notification Service** for real-time alerts
- **SAP Workflow Management** for approval workflows
- **SAP Cloud Platform Email** for email notifications
- **SAP BTP Logging** for centralized logging

## Troubleshooting

**Issue**: Agents not starting  
**Solution**: Check SAP AI Core credentials in `.env`

**Issue**: No deployment found  
**Solution**: Verify `AICORE_DEPLOYMENT_NAME` is correct

**Issue**: Escalations not saving  
**Solution**: Check write permissions for `escalations.json`

## Development

To add new agents:

1. Create folder: `new_agent/`
2. Add `agent.py` with agent definition
3. Add `__init__.py` to export agent
4. Update `support_workflow.py` to include in workflow

## License

Internal use only - CPIT Consulting Hours
