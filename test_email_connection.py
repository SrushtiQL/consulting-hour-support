#!/usr/bin/env python3
"""
Simple Email Test - Diagnose SMTP Connection Issues
"""

import os
import smtplib
import sys
from email.mime.text import MIMEText

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    print("⚠️  dotenv not installed, using system environment variables")

def test_smtp_connection():
    print("=" * 70)
    print("📧 SMTP CONNECTION TEST")
    print("=" * 70)
    
    # Get credentials
    smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
    smtp_port = int(os.getenv("SMTP_PORT", "587"))
    smtp_username = os.getenv("SMTP_USERNAME")
    smtp_password = os.getenv("SMTP_PASSWORD")
    to_email = os.getenv("MANAGER_EMAIL", smtp_username)
    
    print(f"\nConfiguration:")
    print(f"  SMTP Server: {smtp_server}")
    print(f"  SMTP Port: {smtp_port}")
    print(f"  Username: {smtp_username if smtp_username else '❌ NOT SET'}")
    print(f"  Password: {'✅ SET' if smtp_password else '❌ NOT SET'}")
    print(f"  To Email: {to_email}")
    print()
    
    if not smtp_username or not smtp_password:
        print("❌ ERROR: SMTP credentials not configured!")
        print("\nTo fix this, either:")
        print("1. Run: python3 setup_email.py")
        print("2. Or set environment variables manually:")
        print("   export SMTP_USERNAME=your-email@gmail.com")
        print("   export SMTP_PASSWORD=your-app-password")
        print("\nFor Gmail, use an App Password:")
        print("   https://support.google.com/accounts/answer/185833")
        return False
    
    try:
        # Test 1: Basic connection
        print("Test 1: Connecting to SMTP server...")
        server = smtplib.SMTP(smtp_server, smtp_port, timeout=10)
        print("✅ Connected successfully!")
        
        # Test 2: TLS
        print("\nTest 2: Starting TLS encryption...")
        server.starttls()
        print("✅ TLS encryption started!")
        
        # Test 3: Authentication
        print("\nTest 3: Authenticating with credentials...")
        server.login(smtp_username, smtp_password)
        print("✅ Authentication successful!")
        
        # Test 4: Send test email
        print("\nTest 4: Sending test email...")
        msg = MIMEText("🎉 This is a test email from the Escalation Tool!\n\nIf you received this, email notifications are working correctly.")
        msg['Subject'] = '✅ Escalation Tool - Test Email'
        msg['From'] = smtp_username
        msg['To'] = to_email
        
        server.send_message(msg)
        print(f"✅ Test email sent to {to_email}!")
        
        server.quit()
        
        print("\n" + "=" * 70)
        print("🎉 ALL TESTS PASSED!")
        print("=" * 70)
        print(f"\nCheck your inbox at: {to_email}")
        print("(Don't forget to check spam/junk folder)")
        return True
        
    except smtplib.SMTPAuthenticationError as e:
        print(f"\n❌ Authentication failed: {e}")
        print("\nPossible causes:")
        print("1. Wrong username or password")
        print("2. For Gmail: Not using an App Password")
        print("3. For Gmail: 2-Step Verification not enabled")
        print("\nSolution:")
        print("- Generate a Gmail App Password: https://myaccount.google.com/apppasswords")
        return False
        
    except smtplib.SMTPConnectError as e:
        print(f"\n❌ Connection failed: {e}")
        print("\nPossible causes:")
        print("1. Wrong SMTP server or port")
        print("2. Firewall blocking connection")
        print("3. Network issues")
        return False
        
    except TimeoutError:
        print("\n❌ Connection timed out!")
        print("\nPossible causes:")
        print("1. Corporate firewall blocking SMTP ports")
        print("2. Network connectivity issues")
        print("3. SMTP server is down")
        print("\nTry:")
        print("1. Check if you're on a corporate network that blocks SMTP")
        print("2. Try using port 465 with SSL instead")
        print("3. Try from a different network (personal wifi, mobile hotspot)")
        return False
        
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        print(f"\nError type: {type(e).__name__}")
        import traceback
        traceback.print_exc()
        return False

def main():
    print("\n")
    success = test_smtp_connection()
    
    if success:
        print("\n✨ Email is configured correctly!")
        print("\nYou can now use:")
        print("  python3 test_escalation.py")
        print()
    else:
        print("\n💡 Need help setting up email?")
        print("\nRun the setup wizard:")
        print("  python3 setup_email.py")
        print("\nOr read the guide:")
        print("  cat EMAIL_SETUP_GUIDE.md")
        print()
        sys.exit(1)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⏸️  Test interrupted by user")
        sys.exit(1)
