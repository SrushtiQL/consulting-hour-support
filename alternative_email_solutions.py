"""
Alternative Email Solution - Uses Gmail API instead of SMTP

This avoids SMTP port blocking issues common on corporate networks.
"""

import os
import base64
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

def send_email_via_api(to_email, subject, html_body, text_body):
    """
    Send email using Gmail API (no SMTP ports needed!)
    
    This is a placeholder - requires Google OAuth setup.
    For now, we'll use a simpler webhook approach.
    """
    print("Gmail API implementation would go here")
    return False


def send_via_webhook(ticket_data):
    """
    Send notification via webhook (Slack, Teams, Discord, etc.)
    This works even when SMTP is blocked.
    """
    import requests
    
    webhook_url = os.getenv("WEBHOOK_URL")
    
    if not webhook_url:
        print("⚠️  No webhook URL configured")
        return False
    
    # Format for Slack/Discord
    if "slack.com" in webhook_url or "discord.com" in webhook_url:
        message = {
            "text": f"🚨 Escalation Alert: {ticket_data['ticket_id']}",
            "blocks": [
                {
                    "type": "header",
                    "text": {
                        "type": "plain_text",
                        "text": f"🚨 Escalation: {ticket_data['ticket_id']}"
                    }
                },
                {
                    "type": "section",
                    "fields": [
                        {"type": "mrkdwn", "text": f"*Priority:* {ticket_data['priority'].upper()}"},
                        {"type": "mrkdwn", "text": f"*Category:* {ticket_data['category']}"},
                    ]
                },
                {
                    "type": "section",
                    "text": {
                        "type": "mrkdwn",
                        "text": f"*Issue:* {ticket_data['issue_summary']}"
                    }
                },
                {
                    "type": "section",
                    "text": {
                        "type": "mrkdwn",
                        "text": f"*User Query:* {ticket_data['user_query']}"
                    }
                }
            ]
        }
    else:
        # Generic webhook format
        message = ticket_data
    
    try:
        response = requests.post(webhook_url, json=message, timeout=10)
        if response.status_code in [200, 201, 204]:
            print(f"✅ Webhook notification sent successfully!")
            return True
        else:
            print(f"⚠️  Webhook returned status: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Webhook failed: {e}")
        return False


def send_via_mailgun(to_email, subject, html_body, text_body):
    """
    Send email via Mailgun API (works even when SMTP is blocked)
    """
    import requests
    
    api_key = os.getenv("MAILGUN_API_KEY")
    domain = os.getenv("MAILGUN_DOMAIN")
    
    if not api_key or not domain:
        return False
    
    try:
        response = requests.post(
            f"https://api.mailgun.net/v3/{domain}/messages",
            auth=("api", api_key),
            data={
                "from": f"Escalation System <noreply@{domain}>",
                "to": to_email,
                "subject": subject,
                "text": text_body,
                "html": html_body
            },
            timeout=10
        )
        
        if response.status_code == 200:
            print(f"✅ Email sent via Mailgun to {to_email}")
            return True
        else:
            print(f"⚠️  Mailgun API error: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Mailgun failed: {e}")
        return False


def send_via_sendgrid(to_email, subject, html_body, text_body):
    """
    Send email via SendGrid API (works even when SMTP is blocked)
    """
    import requests
    
    api_key = os.getenv("SENDGRID_API_KEY")
    from_email = os.getenv("SENDGRID_FROM_EMAIL", "noreply@example.com")
    
    if not api_key:
        return False
    
    try:
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        data = {
            "personalizations": [{"to": [{"email": to_email}]}],
            "from": {"email": from_email},
            "subject": subject,
            "content": [
                {"type": "text/plain", "value": text_body},
                {"type": "text/html", "value": html_body}
            ]
        }
        
        response = requests.post(
            "https://api.sendgrid.com/v3/mail/send",
            headers=headers,
            json=data,
            timeout=10
        )
        
        if response.status_code == 202:
            print(f"✅ Email sent via SendGrid to {to_email}")
            return True
        else:
            print(f"⚠️  SendGrid API error: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ SendGrid failed: {e}")
        return False


print("""
SMTP is blocked on your network. Here are alternative solutions:

1. **Webhook Notification (Easiest)**
   - Works immediately, no SMTP needed
   - Send to Slack, Discord, or Microsoft Teams
   - Set WEBHOOK_URL in your .env file
   
   Example for Slack:
   WEBHOOK_URL=https://hooks.slack.com/services/YOUR/WEBHOOK/URL

2. **Mailgun API (Free tier available)**
   - Sign up at: https://www.mailgun.com/
   - Get API key and domain
   - Set in .env:
     MAILGUN_API_KEY=your-api-key
     MAILGUN_DOMAIN=your-domain.mailgun.org

3. **SendGrid API (Free tier: 100 emails/day)**
   - Sign up at: https://sendgrid.com/
   - Get API key
   - Set in .env:
     SENDGRID_API_KEY=your-api-key
     SENDGRID_FROM_EMAIL=noreply@yourdomain.com

4. **Use from a different network**
   - Try from home WiFi or mobile hotspot
   - Corporate networks often block SMTP ports
""")
