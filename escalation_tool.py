"""Escalation Tool for CPIT Consulting Hour Support Agent

This tool allows the agent to escalate requests to a manager when it cannot
resolve the issue on its own.
"""

import json
import os
from datetime import datetime
from typing import Any, Dict, List, Optional, Annotated
from dataclasses import dataclass, asdict

from agent_framework import AIFunction
from pydantic import BaseModel, Field

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # dotenv not installed, will use system environment variables


@dataclass
class EscalationTicket:
    """Represents an escalation ticket"""
    ticket_id: str
    timestamp: str
    user_query: str
    conversation_history: List[Dict[str, str]]
    issue_summary: str
    attempted_solutions: List[str]
    reason_for_escalation: str
    priority: str  # low, medium, high, critical
    category: str  # technical, access, infrastructure, other
    manager_email: Optional[str] = None
    status: str = "pending"


class EscalationInput(BaseModel):
    """Input schema for escalation tool"""
    issue_summary: Annotated[str, Field(description="A concise summary of the issue (1-2 sentences)")]
    user_query: Annotated[str, Field(description="The original user request or question")]
    attempted_solutions: Annotated[List[str], Field(
        description="List of solutions or approaches already tried",
        default_factory=list
    )]
    reason_for_escalation: Annotated[str, Field(description="Specific reason why this needs escalation")]
    priority: Annotated[str, Field(
        description="Priority level: low, medium, high, or critical",
        pattern="^(low|medium|high|critical)$"
    )]
    category: Annotated[str, Field(
        description="Category: technical, access, infrastructure, credentials, or other",
        pattern="^(technical|access|infrastructure|credentials|other)$"
    )]
    conversation_context: Annotated[List[Dict[str, str]], Field(
        description="Recent conversation history for context (last 5-10 messages)",
        default_factory=list
    )]


class EscalationManager:
    """
    Manager for escalating support requests to a manager when the agent
    cannot resolve the issue.
    
    This manager:
    - Creates a structured escalation ticket
    - Logs the escalation for tracking
    - Sends notification (email/webhook) to managers
    - Returns a ticket reference number to the user
    """
    
    def __init__(
        self,
        manager_email: Optional[str] = None,
        escalation_log_path: str = "./escalations.json",
        webhook_url: Optional[str] = None
    ):
        """
        Initialize the escalation manager.
        
        Args:
            manager_email: Email address to notify for escalations
            escalation_log_path: Path to store escalation logs
            webhook_url: Optional webhook URL for notifications (e.g., Slack, Teams)
        """
        self.manager_email = manager_email or os.getenv("MANAGER_EMAIL", "manager@example.com")
        self.escalation_log_path = escalation_log_path
        self.webhook_url = webhook_url or os.getenv("ESCALATION_WEBHOOK_URL")
    
    def _generate_ticket_id(self) -> str:
        """Generate a unique ticket ID"""
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        return f"ESC-{timestamp}"
    
    def _save_escalation(self, ticket: EscalationTicket) -> None:
        """Save escalation to log file"""
        # Load existing escalations
        escalations = []
        if os.path.exists(self.escalation_log_path):
            try:
                with open(self.escalation_log_path, 'r') as f:
                    escalations = json.load(f)
            except json.JSONDecodeError:
                escalations = []
        
        # Add new escalation
        escalations.append(asdict(ticket))
        
        # Save back to file
        with open(self.escalation_log_path, 'w') as f:
            json.dump(escalations, f, indent=2)
    
    def _send_notification(self, ticket: EscalationTicket) -> bool:
        """
        Send notification to manager via email or webhook.
        
        Tries multiple methods:
        1. SMTP email (if configured and ports not blocked)
        2. Webhook (Slack, Teams, Discord)
        3. Falls back to file-only logging
        """
        notification_message = f"""
🚨 ESCALATION ALERT 🚨

Ticket ID: {ticket.ticket_id}
Priority: {ticket.priority.upper()}
Category: {ticket.category}
Timestamp: {ticket.timestamp}

User Query:
{ticket.user_query}

Issue Summary:
{ticket.issue_summary}

Reason for Escalation:
{ticket.reason_for_escalation}

Attempted Solutions:
{chr(10).join(f'- {solution}' for solution in ticket.attempted_solutions or ['None'])}

Status: {ticket.status}

Please review and take appropriate action.
"""
        
        # Log the notification to console
        print(f"\n{'='*60}")
        print(f"📧 ATTEMPTING TO SEND NOTIFICATION TO: {self.manager_email}")
        print(notification_message)
        print(f"{'='*60}\n")
        
        # Try webhook first (no SMTP port blocking issues)
        if self._try_webhook_notification(ticket):
            return True
        
        # Try SMTP email
        if self._try_smtp_email(ticket, notification_message):
            return True
        
        # Fallback: Save to a pending notifications file
        print("⚠️  Could not send email/webhook notification.")
        print("📝 Notification saved to pending_notifications.json")
        print("💡 See alternative_email_solutions.py for options")
        
        self._save_pending_notification(ticket)
        return False
    
    def _try_webhook_notification(self, ticket: EscalationTicket) -> bool:
        """Try to send notification via webhook"""
        if not self.webhook_url:
            return False
        
        try:
            import requests
            
            print(f"📡 Trying webhook notification...")
            
            # Format message for Slack/Discord
            message = {
                "text": f"🚨 Escalation Alert: {ticket.ticket_id}",
                "blocks": [
                    {
                        "type": "header",
                        "text": {
                            "type": "plain_text",
                            "text": f"🚨 Support Escalation: {ticket.ticket_id}"
                        }
                    },
                    {
                        "type": "section",
                        "fields": [
                            {"type": "mrkdwn", "text": f"*Priority:* {ticket.priority.upper()}"},
                            {"type": "mrkdwn", "text": f"*Category:* {ticket.category}"},
                        ]
                    },
                    {
                        "type": "section",
                        "text": {
                            "type": "mrkdwn",
                            "text": f"*Issue:* {ticket.issue_summary}\n\n*User Query:* {ticket.user_query}"
                        }
                    }
                ]
            }
            
            response = requests.post(self.webhook_url, json=message, timeout=10)
            
            if response.status_code in [200, 201, 204]:
                print(f"✅ Webhook notification sent successfully!")
                return True
            else:
                print(f"⚠️  Webhook returned status {response.status_code}")
                return False
                
        except Exception as e:
            print(f"⚠️  Webhook notification failed: {e}")
            return False
    
    def _try_smtp_email(self, ticket: EscalationTicket, text_message: str) -> bool:
        """Try to send email via SMTP"""
        try:
            import smtplib
            from email.mime.text import MIMEText
            from email.mime.multipart import MIMEMultipart
            
            # Get SMTP credentials
            smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
            smtp_port = int(os.getenv("SMTP_PORT", "587"))
            smtp_username = os.getenv("SMTP_USERNAME")
            smtp_password = os.getenv("SMTP_PASSWORD")
            
            if not smtp_username or not smtp_password:
                return False
            
            # Create message
            msg = MIMEMultipart('alternative')
            msg['Subject'] = f'🚨 [{ticket.priority.upper()}] Support Escalation: {ticket.ticket_id}'
            msg['From'] = smtp_username
            msg['To'] = self.manager_email
            
            # Create HTML version
            html_body = f"""
            <html>
            <head>
                <style>
                    body {{ font-family: Arial, sans-serif; }}
                    .header {{ background-color: #d62828; color: white; padding: 20px; }}
                    .content {{ padding: 20px; }}
                    .info {{ background-color: #f8f9fa; padding: 15px; margin: 10px 0; border-left: 4px solid #007bff; }}
                    .priority-high {{ border-left-color: #dc3545; }}
                    .priority-critical {{ border-left-color: #721c24; background-color: #f8d7da; }}
                    .footer {{ background-color: #f8f9fa; padding: 15px; margin-top: 20px; }}
                </style>
            </head>
            <body>
                <div class="header">
                    <h1>🚨 Support Escalation Alert</h1>
                </div>
                <div class="content">
                    <div class="info priority-{ticket.priority}">
                        <h2>Ticket: {ticket.ticket_id}</h2>
                        <p><strong>Priority:</strong> <span style="color: #dc3545;">{ticket.priority.upper()}</span></p>
                        <p><strong>Category:</strong> {ticket.category}</p>
                        <p><strong>Timestamp:</strong> {ticket.timestamp}</p>
                    </div>
                    
                    <h3>User Query</h3>
                    <p>{ticket.user_query}</p>
                    
                    <h3>Issue Summary</h3>
                    <p>{ticket.issue_summary}</p>
                    
                    <h3>Reason for Escalation</h3>
                    <p>{ticket.reason_for_escalation}</p>
                    
                    <h3>Attempted Solutions</h3>
                    <ul>
                        {''.join(f'<li>{solution}</li>' for solution in ticket.attempted_solutions or ['None'])}
                    </ul>
                    
                    <div class="footer">
                        <p><strong>Status:</strong> {ticket.status}</p>
                        <p>Please review and take appropriate action.</p>
                    </div>
                </div>
            </body>
            </html>
            """
            
            # Attach both versions
            part1 = MIMEText(text_message, 'plain')
            part2 = MIMEText(html_body, 'html')
            msg.attach(part1)
            msg.attach(part2)
            
            # Send email with timeout
            print(f"📤 Trying SMTP email to {smtp_server}:{smtp_port}...")
            with smtplib.SMTP(smtp_server, smtp_port, timeout=15) as server:
                server.set_debuglevel(0)
                server.starttls()
                server.login(smtp_username, smtp_password)
                server.send_message(msg)
            
            print(f"✅ Email successfully sent to {self.manager_email}!")
            return True
            
        except Exception as e:
            print(f"⚠️  SMTP email failed: {e}")
            return False
    
    def _save_pending_notification(self, ticket: EscalationTicket) -> None:
        """Save notification to pending file if other methods fail"""
        try:
            pending_file = "pending_notifications.json"
            pending = []
            
            if os.path.exists(pending_file):
                with open(pending_file, 'r') as f:
                    pending = json.load(f)
            
            pending.append(asdict(ticket))
            
            with open(pending_file, 'w') as f:
                json.dump(pending, f, indent=2)
                
        except Exception as e:
            print(f"⚠️  Could not save pending notification: {e}")
    
    async def escalate(self, escalation_input: EscalationInput) -> str:
        """
        Execute the escalation process.
        
        Args:
            escalation_input: The escalation input data
        
        Returns:
            str: Success message with ticket information
        """
        # Create escalation ticket
        ticket = EscalationTicket(
            ticket_id=self._generate_ticket_id(),
            timestamp=datetime.now().isoformat(),
            user_query=escalation_input.user_query,
            conversation_history=escalation_input.conversation_context,
            issue_summary=escalation_input.issue_summary,
            attempted_solutions=escalation_input.attempted_solutions,
            reason_for_escalation=escalation_input.reason_for_escalation,
            priority=escalation_input.priority,
            category=escalation_input.category,
            manager_email=self.manager_email,
            status="pending"
        )
        
        # Save escalation
        try:
            self._save_escalation(ticket)
        except Exception as e:
            return f"❌ Failed to save escalation: {str(e)}"
        
        # Send notification
        notification_sent = self._send_notification(ticket)
        
        # Prepare response
        response_text = f"""
✅ **Issue Escalated Successfully**

Your request has been escalated to our support team.

**Ticket Reference:** {ticket.ticket_id}
**Priority:** {escalation_input.priority.upper()}
**Status:** Pending Manager Review

A manager will review your case and reach out to you shortly. Please keep this ticket reference number for tracking purposes.

**What happens next:**
1. A manager will review the escalation within 2-4 hours (priority dependent)
2. You will receive a follow-up via your registered contact method
3. The manager may reach out for additional information if needed

Thank you for your patience!
"""
        
        return response_text


def create_escalation_tool(
    manager_email: Optional[str] = None,
    escalation_log_path: str = "./escalations.json",
    webhook_url: Optional[str] = None
) -> AIFunction:
    """
    Create an escalation tool as an AIFunction.
    
    Args:
        manager_email: Email address to notify for escalations
        escalation_log_path: Path to store escalation logs
        webhook_url: Optional webhook URL for notifications
    
    Returns:
        AIFunction configured for escalations
    """
    manager = EscalationManager(
        manager_email=manager_email,
        escalation_log_path=escalation_log_path,
        webhook_url=webhook_url
    )
    
    return AIFunction(
        name="escalate_issue",
        description=(
            "Escalates a support request to a manager when the agent cannot resolve it. "
            "Use this when: 1) The issue is outside your domain (e.g., SAP infrastructure, "
            "credentials, system access), 2) Multiple solution attempts have failed, "
            "3) The user explicitly requests human assistance, or 4) The issue requires "
            "privileged access or actions you cannot perform."
        ),
        func=manager.escalate,
        input_model=EscalationInput,
        approval_mode="never_require"
    )
