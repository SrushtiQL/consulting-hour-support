"""Test script for the Escalation Tool

This script demonstrates how the escalation tool works without running the full agent.
"""

import os
import asyncio
from escalation_tool import EscalationManager, EscalationInput

async def main():
    print("🚨 Escalation Tool Test")
    print("=" * 60)
    
    # Get manager email from user
    manager_email = input("\n📧 Enter your email address for testing: ").strip()
    
    if not manager_email:
        manager_email = "manager@example.com"
        print(f"Using default email: {manager_email}")
    
    # Initialize the escalation manager
    escalation_manager = EscalationManager(
        manager_email=manager_email,
        escalation_log_path="./escalations.json"
    )
    
    print(f"\n✅ Escalation manager initialized")
    print(f"📧 Notifications will be sent to: {manager_email}")
    print(f"💾 Escalations will be logged to: ./escalations.json")
    
    # Test scenario
    print("\n" + "=" * 60)
    print("📝 Testing Escalation Scenario")
    print("=" * 60)
    
    # Simulate an escalation
    print("\nScenario: User cannot connect to SAP HANA database\n")
    
    escalation_input = EscalationInput(
        issue_summary="Database connection failure after multiple troubleshooting attempts",
        user_query="I can't connect to the SAP HANA database. I keep getting timeout errors.",
        attempted_solutions=[
            "Verified connection string format",
            "Checked network connectivity using ping",
            "Tested database credentials",
            "Reviewed firewall settings"
        ],
        reason_for_escalation="Issue requires infrastructure team to check SAP HANA server status and firewall rules. User has tried standard troubleshooting steps without success.",
        priority="high",
        category="infrastructure",
        conversation_context=[
            {"role": "user", "content": "I need help connecting to the SAP HANA database"},
            {"role": "assistant", "content": "I can help you with that. Let me ask some questions first..."},
            {"role": "user", "content": "The connection times out after 30 seconds"},
            {"role": "assistant", "content": "Let's check your connection string..."},
            {"role": "user", "content": "I've verified the connection string is correct"},
            {"role": "assistant", "content": "Let me help you check network connectivity..."}
        ]
    )
    
    result = await escalation_manager.escalate(escalation_input)
    
    # Display result
    print("\n" + "=" * 60)
    print("📊 ESCALATION RESULT")
    print("=" * 60)
    print(result)
    
    # Show how to view the escalation log
    print("\n" + "=" * 60)
    print("📁 To view all escalations, run:")
    print("=" * 60)
    print("cat escalations.json | python3 -m json.tool")
    print("\nOr open the file: escalations.json")
    
    # Test another scenario
    print("\n\n" + "=" * 60)
    run_another = input("Would you like to test another escalation? (y/n): ").strip().lower()
    
    if run_another == 'y':
        print("\n" + "=" * 60)
        print("📝 Custom Escalation Test")
        print("=" * 60)
        
        custom_query = input("\nEnter user query: ").strip() or "Need help with system access"
        custom_summary = input("Enter issue summary: ").strip() or "User unable to access system"
        custom_reason = input("Enter escalation reason: ").strip() or "Requires admin intervention"
        
        print("\nSelect priority:")
        print("1. Low")
        print("2. Medium")
        print("3. High")
        print("4. Critical")
        priority_choice = input("Enter choice (1-4): ").strip() or "2"
        priority_map = {"1": "low", "2": "medium", "3": "high", "4": "critical"}
        priority = priority_map.get(priority_choice, "medium")
        
        print("\nSelect category:")
        print("1. Technical")
        print("2. Access")
        print("3. Infrastructure")
        print("4. Credentials")
        print("5. Other")
        category_choice = input("Enter choice (1-5): ").strip() or "1"
        category_map = {"1": "technical", "2": "access", "3": "infrastructure", "4": "credentials", "5": "other"}
        category = category_map.get(category_choice, "technical")
        
        escalation_input2 = EscalationInput(
            issue_summary=custom_summary,
            user_query=custom_query,
            attempted_solutions=["Initial troubleshooting completed"],
            reason_for_escalation=custom_reason,
            priority=priority,
            category=category,
            conversation_context=[
                {"role": "user", "content": custom_query},
                {"role": "assistant", "content": "I'll help you with this issue..."}
            ]
        )
        
        result2 = await escalation_manager.escalate(escalation_input2)
        
        print("\n" + "=" * 60)
        print("📊 CUSTOM ESCALATION RESULT")
        print("=" * 60)
        print(result2)
    
    print("\n\n✨ Test completed!")
    print("Check escalations.json for saved escalation records.\n")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
    except Exception as e:
        print(f"\n❌ Error during test: {e}")
        import traceback
        traceback.print_exc()
