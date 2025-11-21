# Email Notification Setup

The escalation tool now supports multiple notification methods. Since SMTP is blocked on your network, here are alternative solutions:

## Option 1: Webhook (RECOMMENDED - Bypasses SMTP blocking)

### For Slack:
1. Go to https://api.slack.com/messaging/webhooks
2. Create an Incoming Webhook for your channel
3. Copy the webhook URL
4. Add to your `.env` file:
```bash
WEBHOOK_URL=https://hooks.slack.com/services/YOUR/WEBHOOK/URL
MANAGER_EMAIL=manager@company.com
```

### For Microsoft Teams:
1. Open your Teams channel
2. Click "..." → "Connectors" → "Incoming Webhook"
3. Configure and copy the webhook URL
4. Add to your `.env` file:
```bash
WEBHOOK_URL=https://sap.webhook.office.com/webhookb2/c0153567-b8a8-4843-a092-b428c49e78dd@42f7676c-f455-423c-82f6-dc2d99791af7/IncomingWebhook/b9752740e1654fe6b09e27f160ad4950/0afbe44e-51e0-4e62-9e2a-7cb3174f24c6/V2BON5ZMvp7wN78eKA3yirRfgpe1rMVBU3amiUXectoag1
MANAGER_EMAIL=manager@company.com
```

## Option 2: SMTP Email (May not work on corporate networks)

Add to your `.env` file:
```bash
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
MANAGER_EMAIL=manager@company.com
```

**Note:** Gmail requires an "App Password" (not your regular password):
1. Go to Google Account → Security → 2-Step Verification
2. At the bottom, select "App passwords"
3. Generate a new app password for "Mail"
4. Use this password in `SMTP_PASSWORD`

## Option 3: SendGrid API

1. Sign up at https://sendgrid.com/
2. Create an API key
3. Add to your `.env` file:
```bash
SENDGRID_API_KEY=your-sendgrid-api-key
MANAGER_EMAIL=manager@company.com
```

## Option 4: No Email (Console Only)

If you don't configure any of the above, escalations will:
- ✅ Still be logged to `escalations.json`
- ✅ Still show in console output
- ⚠️ But won't send email/webhook notifications

## Testing

After configuration, restart the application:
```bash
pkill -f "python3 main.py"
python3 main.py
```

Then test with: "I need to speak with a manager about this urgent issue"

## Current Status

Your escalations are being logged to `escalations.json` but notifications are not configured.
Choose one of the options above to enable email/webhook notifications.
