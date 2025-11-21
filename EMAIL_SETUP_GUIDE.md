# Email Setup Guide for Escalation Tool

## Overview
The escalation tool can send **real emails** to managers. This guide shows you how to configure it.

## Gmail Setup (Recommended)

### Step 1: Generate Gmail App Password

Since Google requires 2-factor authentication, you need to create an "App Password":

1. Go to your Google Account: https://myaccount.google.com/
2. Click **Security** in the left menu
3. Under "How you sign in to Google", click **2-Step Verification** (enable if not already)
4. Scroll down and click **App passwords**
5. Select **Mail** and **Other (Custom name)**
6. Enter name: "Escalation Tool"
7. Click **Generate**
8. **Copy the 16-character password** (you won't see it again!)

### Step 2: Set Environment Variables

Create a `.env` file in your project directory:

```bash
# Create .env file
cat > .env << 'EOF'
# Email Configuration
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password-here

# Manager Email (who receives escalations)
MANAGER_EMAIL=manager-email@example.com
EOF
```

Replace:
- `your-email@gmail.com` with your Gmail address
- `your-app-password-here` with the 16-character app password from Step 1
- `manager-email@example.com` with the email address that should receive escalations

### Step 3: Load Environment Variables

**Option A: Using Python dotenv (Recommended)**

Install python-dotenv if not already installed:
```bash
pip install python-dotenv
```

The escalation tool will automatically load the `.env` file.

**Option B: Export manually in terminal**

```bash
export SMTP_SERVER=smtp.gmail.com
export SMTP_PORT=587
export SMTP_USERNAME=your-email@gmail.com
export SMTP_PASSWORD=your-app-password-here
export MANAGER_EMAIL=manager-email@example.com
```

### Step 4: Test Email Sending

Run the test script:
```bash
source venv/bin/activate
python3 test_escalation.py
```

You should receive an actual email at the manager's email address!

---

## Other Email Providers

### Outlook/Office 365

```bash
SMTP_SERVER=smtp-mail.outlook.com
SMTP_PORT=587
SMTP_USERNAME=your-email@outlook.com
SMTP_PASSWORD=your-password
```

### Yahoo Mail

```bash
SMTP_SERVER=smtp.mail.yahoo.com
SMTP_PORT=587
SMTP_USERNAME=your-email@yahoo.com
SMTP_PASSWORD=your-app-password
```

Note: Yahoo also requires app passwords if 2FA is enabled.

### SAP Email Server

If you're using SAP's internal email server:

```bash
SMTP_SERVER=mail.sap.corp
SMTP_PORT=587
SMTP_USERNAME=your-sap-username
SMTP_PASSWORD=your-sap-password
```

Contact your IT department for the exact SMTP server details.

---

## Quick Test with Your Email

To quickly test with your own email (send to yourself):

```bash
export SMTP_USERNAME=srushti.pawar@sap.com
export SMTP_PASSWORD=your-app-password
export MANAGER_EMAIL=srushti.pawar@sap.com  # Send to yourself for testing

source venv/bin/activate
python3 test_escalation.py
```

When prompted, enter your email address again, and you should receive the escalation email!

---

## Troubleshooting

### Error: "Username and Password not accepted"
- Make sure you're using an **App Password**, not your regular password
- Check that 2-Step Verification is enabled in Google
- Verify the username is your full email address

### Error: "Connection timed out"
- Check your firewall settings
- Some corporate networks block SMTP ports
- Try port 465 (SSL) instead of 587 (TLS)

### Error: "SMTP_USERNAME not set"
- Environment variables are not loaded
- Make sure you ran `export` commands or have `.env` file
- Try running commands in the same terminal session

### Email not received?
- Check spam/junk folder
- Verify the manager email address is correct
- Check email quotas (some accounts have sending limits)
- Review email logs in your email provider

---

## Security Best Practices

1. **Never commit `.env` file to git**
   ```bash
   echo ".env" >> .gitignore
   ```

2. **Use App Passwords, not regular passwords**
   - More secure
   - Can be revoked independently
   - Limited scope

3. **Rotate passwords regularly**
   - Change app passwords every 90 days
   - Revoke unused app passwords

4. **Limit access to credentials**
   - Only share with authorized team members
   - Use secret management tools in production (AWS Secrets Manager, Azure Key Vault)

---

## Production Deployment

For production environments, consider:

### SendGrid (Recommended for production)
```python
import os
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail

message = Mail(
    from_email='noreply@yourcompany.com',
    to_emails=ticket.manager_email,
    subject=f'[{ticket.priority.upper()}] Support Escalation: {ticket.ticket_id}',
    html_content=html_body
)

sg = SendGridAPIClient(os.environ.get('SENDGRID_API_KEY'))
response = sg.send(message)
```

### AWS SES (Simple Email Service)
```python
import boto3

ses = boto3.client('ses', region_name='us-east-1')

response = ses.send_email(
    Source='noreply@yourcompany.com',
    Destination={'ToAddresses': [ticket.manager_email]},
    Message={
        'Subject': {'Data': f'[{ticket.priority.upper()}] Escalation: {ticket.ticket_id}'},
        'Body': {'Html': {'Data': html_body}}
    }
)
```

---

## Testing Checklist

- [ ] Environment variables are set
- [ ] Gmail app password generated (if using Gmail)
- [ ] `.env` file created with correct credentials
- [ ] Test script runs without errors
- [ ] Email received in inbox (check spam folder)
- [ ] HTML formatting looks correct
- [ ] All ticket details are included

---

**Need Help?**

If you're still having issues, please provide:
1. The error message
2. Email provider you're using
3. Whether you're on a corporate network
4. Output of: `python3 -c "import os; print('SMTP_USERNAME:', os.getenv('SMTP_USERNAME', 'NOT SET'))"`
