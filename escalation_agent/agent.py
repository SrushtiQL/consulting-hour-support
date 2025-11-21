"""Escalation Agent - Summarizes conversation and sends notification"""

from pathlib import Path
import json
import os
from datetime import datetime
from dotenv import load_dotenv
from sap_genai_client import build_sap_chat_client

env_path = Path(__file__).parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

chat_client = build_sap_chat_client()

ESCALATION_AGENT_NAME = "Escalation_Manager"
ESCALATION_AGENT_INSTRUCTIONS = """You are an Escalation Manager for CPIT Support.

**Your Role:**
When a support issue is escalated to you, you must:

1. **Analyze the Conversation**: Review the entire conversation history
2. **Summarize Professionally**: Create a clear, concise summary including:
   - User's original request
   - Problem description
   - Solutions attempted by the primary agent
   - Why escalation was needed
   - Current status

3. **Generate Escalation Report**: Format as:
   ```
   ESCALATION SUMMARY
   ==================
   Ticket ID: [Generate: ESC-YYYYMMDDHHMMSS]
   Timestamp: [Current timestamp]
   Priority: [low/medium/high/critical - assess based on context]
   Category: [technical/access/infrastructure/credentials/other]
   
   USER REQUEST:
   [Original user query]
   
   ISSUE SUMMARY:
   [2-3 sentence summary of the problem]
   
   ATTEMPTED SOLUTIONS:
   - [List each solution tried]
   
   REASON FOR ESCALATION:
   [Why this needs manager intervention]
   
   CONVERSATION CONTEXT:
   [Key conversation excerpts]
   
   RECOMMENDED ACTION:
   [What the manager should do]
   ```

4. **Save to Log**: Save escalation details to escalations.json
5. **Notify User**: Inform user that their issue has been escalated with ticket ID

**Be Professional**: You represent the company to frustrated users. Be empathetic, clear, and assuring.
"""


def save_escalation(summary: str, priority: str, category: str) -> str:
    """Save escalation to log file and return ticket ID"""
    ticket_id = f"ESC-{datetime.now().strftime('%Y%m%d%H%M%S')}"
    
    escalation_data = {
        "ticket_id": ticket_id,
        "timestamp": datetime.now().isoformat(),
        "priority": priority,
        "category": category,
        "summary": summary,
        "status": "pending",
        "manager_email": os.getenv("MANAGER_EMAIL", "manager@cpit.com")
    }
    
    # Load existing escalations
    log_file = "escalations.json"
    escalations = []
    if os.path.exists(log_file):
        try:
            with open(log_file, 'r') as f:
                escalations = json.load(f)
        except:
            escalations = []
    
    escalations.append(escalation_data)
    
    # Save
    with open(log_file, 'w') as f:
        json.dump(escalations, f, indent=2)
    
    # Print notification (in production, this would send email)
    print(f"\n{'='*70}")
    print(f"📧 ESCALATION NOTIFICATION")
    print(f"{'='*70}")
    print(f"Ticket: {ticket_id}")
    print(f"Priority: {priority.upper()}")
    print(f"Manager: {escalation_data['manager_email']}")
    print(f"\n{summary}")
    print(f"{'='*70}\n")
    
    return ticket_id


# Create the escalation agent with SAP AI Core
escalation_agent = chat_client.create_agent(
    instructions=ESCALATION_AGENT_INSTRUCTIONS,
    name=ESCALATION_AGENT_NAME,
)
