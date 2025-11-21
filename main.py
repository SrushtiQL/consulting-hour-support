"""Main Entry Point - CPIT Support System with SAP AI Core"""

import logging
from agent_framework.devui import serve
from support_workflow import support_workflow
from conversation_tracker import tracker
from primary_agent.agent import add_to_conversation_history

def main():
    """Launch the CPIT support workflow with DevUI"""
    
    # Setup logging
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    logger = logging.getLogger(__name__)

    logger.info("=" * 70)
    logger.info("🚀 Starting CPIT Support System with SAP AI Core")
    logger.info("=" * 70)
    logger.info("")
    logger.info("📍 Available at: http://localhost:8090")
    logger.info("🔑 Entity ID: support_workflow")
    logger.info("")
    logger.info("Features:")
    logger.info("  ✅ Primary Support Agent (SAP AI Core)")
    logger.info("  ✅ Built-in Escalation Tool")
    logger.info("  ✅ Automatic Ticket Generation")
    logger.info("  ✅ Conversation History Tracking")
    logger.info("  ✅ AI-Generated Summaries")
    logger.info("")
    logger.info("💾 Conversation history saved to: conversations.json")
    logger.info("🎫 Escalations saved to: escalations.json")
    logger.info("")
    logger.info("The agent will only escalate when necessary!")
    logger.info("=" * 70)

    # Launch server with the workflow
    serve(
        entities=[support_workflow], 
        port=8090, 
        auto_open=True
    )


if __name__ == "__main__":
    main()
