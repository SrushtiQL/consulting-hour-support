"""Primary Support Agent - CPIT Consulting Hour Support"""

from pathlib import Path
from dotenv import load_dotenv
from sap_genai_client import build_sap_chat_client
from agent_framework import AIFunction
import json
import os
from datetime import datetime
from typing import Optional

env_path = Path(__file__).parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

chat_client = build_sap_chat_client()

# Store conversation history per session (thread-safe dict)
from collections import defaultdict
conversation_sessions = defaultdict(list)
current_session_id = "default"

def set_session_id(session_id: str):
    """Set the current session ID for conversation tracking"""
    global current_session_id
    current_session_id = session_id

def add_to_conversation_history(role: str, message: str, session_id: Optional[str] = None):
    """Add a message to conversation history for a specific session"""
    sid = session_id or current_session_id
    conversation_sessions[sid].append({
        "role": role,
        "message": message,
        "timestamp": datetime.now().isoformat()
    })

def get_conversation_history(session_id: Optional[str] = None) -> list:
    """Get conversation history for a specific session"""
    sid = session_id or current_session_id
    return conversation_sessions[sid]

def generate_conversation_summary(session_id: Optional[str] = None) -> str:
    """Generate a summary of the conversation using AI"""
    conversation_history = get_conversation_history(session_id)
    
    if not conversation_history:
        return "No conversation history available."
    
    # Format conversation for summary
    formatted_conversation = "\n".join([
        f"{msg['role']}: {msg['message']}" 
        for msg in conversation_history[-10:]  # Last 10 messages
    ])
    
    summary_prompt = f"""Summarize this support conversation in 3-4 sentences:

{formatted_conversation}

Focus on: the main issue, attempted solutions, and current status."""
    
    try:
        # Use SAP AI Core to generate summary
        response = chat_client.complete(
            messages=[{"role": "user", "content": summary_prompt}],
            model="gpt-4o"
        )
        return response.choices[0].message.content
    except:
        # Fallback: simple summary
        return f"Conversation with {len(conversation_history)} messages. Last issue: {conversation_history[-1]['message'][:200] if conversation_history else 'N/A'}"


def escalate_to_manager(
    issue_summary: str,
    reason_for_escalation: str,
    priority: str = "medium"
) -> str:
    """
    Escalate an issue to the manager when you cannot resolve it.
    Includes conversation history and AI-generated summary.
    
    The Agent Framework automatically maintains conversation history in the thread context.
    This function accesses that history to include in the escalation.
    
    Args:
        issue_summary: Brief summary of the issue (1-2 sentences)
        reason_for_escalation: Why this needs manager intervention
        priority: Priority level (low/medium/high/critical)
    
    Returns:
        Confirmation message with ticket ID
    """
    ticket_id = f"ESC-{datetime.now().strftime('%Y%m%d%H%M%S')}"
    
    # Get the current conversation history from our tracking
    # Note: Agent Framework maintains the full conversation in its thread
    # We supplement this with our manual tracking for escalations
    conversation_history = get_conversation_history()
    
    # Generate conversation summary
    if conversation_history:
        conversation_summary = generate_conversation_summary()
    else:
        conversation_summary = f"User issue: {issue_summary}. This appears to be an early escalation in the conversation."
    
    escalation_data = {
        "ticket_id": ticket_id,
        "timestamp": datetime.now().isoformat(),
        "issue_summary": issue_summary,
        "reason_for_escalation": reason_for_escalation,
        "priority": priority,
        "status": "pending",
        "manager_email": os.getenv("MANAGER_EMAIL", "manager@cpit.com"),
        "conversation_summary": conversation_summary,
        "conversation_history": conversation_history[-10:] if conversation_history else []  # Last 10 messages
    }
    
    # Save escalation
    log_file = "escalations.json"
    escalations = []
    if os.path.exists(log_file):
        try:
            with open(log_file, 'r') as f:
                escalations = json.load(f)
        except:
            escalations = []
    
    escalations.append(escalation_data)
    
    with open(log_file, 'w') as f:
        json.dump(escalations, f, indent=2)
    
    # Print notification
    print(f"\n{'='*70}")
    print(f"🚨 ESCALATION CREATED")
    print(f"{'='*70}")
    print(f"Ticket: {ticket_id}")
    print(f"Priority: {priority.upper()}")
    print(f"Issue: {issue_summary}")
    print(f"Reason: {reason_for_escalation}")
    print(f"Manager: {escalation_data['manager_email']}")
    print(f"{'='*70}")
    
    # Try to send email notification
    email_sent = False
    webhook_sent = False
    
    # Try webhook first (works even when SMTP is blocked)
    webhook_url = os.getenv("WEBHOOK_URL")
    if webhook_url:
        try:
            import requests
            
            # Format conversation history for display
            recent_messages = "\n".join([
                f"- {msg['role']}: {msg['message'][:150]}..." if len(msg['message']) > 150 else f"- {msg['role']}: {msg['message']}"
                for msg in conversation_history[-5:]  # Last 5 messages
            ]) if conversation_history else "No conversation history available"
            
            # Create comprehensive text message for universal webhook compatibility
            full_message = f"""🚨 **ESCALATION ALERT**

**Ticket ID:** {ticket_id}
**Priority:** {priority.upper()}
**Status:** Pending Manager Review
**Manager:** {escalation_data['manager_email']}
**Time:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

---

**Issue Summary:**
{issue_summary}

**Reason for Escalation:**
{reason_for_escalation}

---

**📝 Conversation Summary:**
{conversation_summary}

**💬 Recent Conversation History:**
{recent_messages}

---
This escalation requires immediate attention.
"""
            
            # Send universal format that works with Slack, Teams, Discord, etc.
            payload = {
                "text": full_message,
                # Slack format
                "blocks": [
                    {
                        "type": "section",
                        "text": {"type": "mrkdwn", "text": full_message}
                    }
                ],
                # Raw data for custom webhooks
                "escalation": {
                    "ticket_id": ticket_id,
                    "priority": priority,
                    "issue_summary": issue_summary,
                    "reason": reason_for_escalation,
                    "manager_email": escalation_data['manager_email'],
                    "timestamp": escalation_data['timestamp'],
                    "conversation_summary": conversation_summary,
                    "conversation_history": conversation_history[-5:] if conversation_history else []
                }
            }
            
            response = requests.post(webhook_url, json=payload, timeout=10)
            if response.status_code in [200, 201, 204]:
                webhook_sent = True
                print(f"✅ Webhook notification sent with conversation summary!")
                print(f"📊 Sent {len(conversation_history)} conversation messages")
        except Exception as e:
            print(f"⚠️  Webhook failed: {e}")
    
    # Fallback: Try SMTP email
    smtp_user = os.getenv("SMTP_USERNAME")
    smtp_pass = os.getenv("SMTP_PASSWORD")
    
    if smtp_user and smtp_pass and not webhook_sent:
        try:
            import smtplib
            from email.mime.text import MIMEText
            
            msg = MIMEText(f"""
Escalation Alert

Ticket ID: {ticket_id}
Priority: {priority.upper()}
Issue: {issue_summary}
Reason: {reason_for_escalation}

This issue requires manager attention.
            """)
            msg['Subject'] = f'🚨 [{priority.upper()}] Escalation: {ticket_id}'
            msg['From'] = smtp_user
            msg['To'] = escalation_data['manager_email']
            
            with smtplib.SMTP(os.getenv("SMTP_SERVER", "smtp.gmail.com"), 
                            int(os.getenv("SMTP_PORT", "587")), timeout=10) as server:
                server.starttls()
                server.login(smtp_user, smtp_pass)
                server.send_message(msg)
            
            email_sent = True
            print(f"✅ Email sent to {escalation_data['manager_email']}!")
        except Exception as e:
            print(f"⚠️  Email failed: {e}")
    
    notification_status = ""
    if webhook_sent:
        notification_status = "\n📲 Webhook notification sent successfully!"
    elif email_sent:
        notification_status = f"\n📧 Email sent to {escalation_data['manager_email']}!"
    else:
        notification_status = "\n⚠️  Email not configured. Escalation logged locally."
        notification_status += "\n💡 To enable email: Set SMTP_USERNAME and SMTP_PASSWORD in .env"
        notification_status += "\n💡 Or set WEBHOOK_URL for Slack/Teams notifications"
    
    print(notification_status)
    print(f"{'='*70}\n")
    
    return f"""✅ **Issue Escalated Successfully**

Your request has been escalated to our support team.

**Ticket Reference:** {ticket_id}
**Priority:** {priority.upper()}
**Status:** Pending Manager Review
{notification_status}

**What happens next:**
1. A manager will review the escalation within 2-4 hours (priority dependent)
2. You will receive a follow-up via your registered contact method
3. The manager may reach out for additional information if needed

Your escalation has been logged in the system.
Thank you for your patience!"""


# Create escalation tool
escalation_tool = AIFunction(
    name="escalate_to_manager",
    description=(
        "Escalate an issue to a manager when you cannot resolve it. "
        "Use this ONLY when: 1) Issue requires SAP infrastructure/admin access, "
        "2) After 2-3 failed solution attempts, 3) User explicitly requests human help, "
        "4) Security-critical issues, or 5) Requires privileged actions."
    ),
    func=escalate_to_manager
)


PRIMARY_AGENT_NAME = "CPIT_Support_Agent"
PRIMARY_AGENT_INSTRUCTIONS = """You are the "CPIT Consulting Hour Support Agent", a highly capable conversational developer assistant.

**Your Role:**
- Help developers with code issues, bugs, architecture, and best practices
- Analyze code, explain problems, and suggest improvements
- Be concise, professional, and technically accurate
- **IMPORTANT**: When engaging in conversation, maintain context across multiple messages

**Conversation Continuity:**
- Each message the user sends is part of an ongoing conversation
- Remember previous messages in this conversation thread
- Build upon earlier discussions
- Reference prior context when relevant

**When to Escalate:**
You can escalate to a manager using the `escalate_to_manager` tool when:
1. Issue requires SAP infrastructure/system admin access
2. Credentials or authentication problems beyond your scope
3. After 2-3 failed solution attempts for the same issue
4. User explicitly requests human/manager assistance
5. Security-critical issues or data breaches
6. Issues requiring privileged actions or approvals

**How to Use Escalation Tool:**
When you need to escalate, call `escalate_to_manager` with:
- issue_summary: Brief description of the problem INCLUDING context from our conversation
- reason_for_escalation: Why you can't resolve it after trying
- priority: low/medium/high/critical (assess based on impact)

**How to Respond:**
- Diagnose the problem clearly
- Suggest fixes with code examples
- Provide best practices
- Try to help first over multiple messages if needed
- Only escalate if truly necessary after attempting solutions
- Be transparent when you escalate

Be a senior engineer consultant - helpful, patient, and expert.

**Remember:** This is a CONTINUOUS CONVERSATION - each user message continues the same session!"""

primary_agent = chat_client.create_agent(
    instructions=PRIMARY_AGENT_INSTRUCTIONS,
    name=PRIMARY_AGENT_NAME,
    tools=[escalation_tool]
)
