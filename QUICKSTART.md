# CPIT Support System - Quick Start

## ✅ Successfully Built!

Your SAP AI Core-powered multi-agent support system is ready!

## 🏗️ What We Built

### 1. **Primary Support Agent** (`primary_agent/`)
   - Handles all technical support queries
   - Powered by SAP AI Core
   - Automatically determines when to escalate

### 2. **Escalation Manager Agent** (`escalation_agent/`)
   - Takes over when primary agent can't resolve
   - Summarizes conversation professionally
   - Generates ticket IDs
   - Logs to `escalations.json`
   - Sends manager notifications

### 3. **Workflow** (`support_workflow.py`)
   - Connects both agents seamlessly
   - Automatic handoff from primary → escalation

## 🚀 Running the Application

```bash
source venv/bin/activate
python3 main.py
```

The DevUI opens at: **http://localhost:8090**

## 📝 How It Works

1. **User asks question** → Primary Agent tries to help
2. **If can't resolve** → Transfers to Escalation Agent
3. **Escalation Agent**:
   - Analyzes conversation
   - Creates professional summary
   - Generates ticket (ESC-YYYYMMDDHHMMSS)
   - Logs to `escalations.json`
   - Notifies manager (console for now)

## 📂 Project Structure

```
Hackathon/
├── primary_agent/         # Primary support agent
│   ├── __init__.py
│   └── agent.py
├── escalation_agent/      # Escalation manager
│   ├── __init__.py
│   └── agent.py
├── sap_genai_client.py    # SAP AI Core client
├── support_workflow.py    # Workflow definition
├── main.py               # Entry point (DevUI)
├── .env                  # SAP AI Core config
└── escalations.json      # Escalation log (auto-created)
```

## 🎯 Key Features

✅ **SAP AI Core Integration** - Both agents use SAP's infrastructure  
✅ **Smart Escalation** - Automatic detection of when to escalate  
✅ **Context Preservation** - Full conversation history maintained  
✅ **Professional Summaries** - AI-generated escalation reports  
✅ **Ticket Management** - Unique IDs and structured logging  
✅ **DevUI Interface** - Visual workflow and chat interface  

## 📧 Escalation Log Format

`escalations.json`:
```json
{
  "ticket_id": "ESC-20251121143022",
  "timestamp": "2025-11-21T14:30:22",
  "priority": "high",
  "category": "infrastructure",
  "summary": "Full escalation summary here...",
  "status": "pending",
  "manager_email": "manager@cpit.com"
}
```

## 🔧 Configuration

In `.env`:
```bash
# SAP AI Core
AICORE_RESOURCE_GROUP=default
AICORE_SCENARIO_ID=foundation-models
AICORE_DEPLOYMENT_NAME=your-deployment
AICORE_API_VERSION=2023-05-15

# Escalations
MANAGER_EMAIL=manager@cpit.com
```

## 🎪 Demo Flow

**Scenario 1: Resolved by Primary Agent**
```
User: "How do I fix this Python error?"
Primary: [provides solution]
User: "Thanks, that worked!"
```

**Scenario 2: Escalation Needed**
```
User: "I can't access the SAP HANA database"
Primary: [tries troubleshooting]
Primary: "I need to escalate this to our infrastructure team"
[Transfers to Escalation Agent]
Escalation: "✅ Escalation created: ESC-20251121143022"
```

## 🚀 Next Steps for Production

1. **Email Integration**
   - Add SMTP/SendGrid for real emails
   - Or use SAP Cloud Platform Email Service

2. **Workflow Management**
   - Integrate with SAP Workflow Management
   - Auto-route to correct manager based on category

3. **Alert Notification**
   - Use SAP Alert Notification Service
   - Real-time manager notifications

4. **Analytics Dashboard**
   - Track escalation trends
   - Monitor resolution times
   - Agent performance metrics

## 🎓 Hackathon Tips

**For Demo:**
1. Open DevUI at http://localhost:8090
2. Show chat with Primary Agent
3. Trigger escalation with: "I need manager help"
4. Show generated `escalations.json`
5. Highlight SAP AI Core integration

**Talking Points:**
- Multi-agent architecture
- SAP AI Core powered
- Automatic escalation detection
- Professional AI-generated summaries
- Production-ready structure

## 🐛 Troubleshooting

**DevUI not opening?**
- Check port 8090 is available
- Manually go to http://localhost:8090

**Agents not responding?**
- Verify SAP AI Core credentials in `.env`
- Check `AICORE_DEPLOYMENT_NAME` is correct

**Escalations not saving?**
- Check write permissions
- Verify working directory

---

**Built with:**
- Microsoft Agent Framework
- SAP AI Core
- Python 3.14

**Status:** ✅ Ready for Demo!
