"""Direct Chat Interface - Bypass DevUI"""

from primary_agent import primary_agent
from agent_framework.messages import Message

def chat():
    """Interactive chat with the agent"""
    print("=" * 70)
    print("🤖 CPIT Support Agent - Direct Chat Interface")
    print("=" * 70)
    print("Type your messages and press Enter. Type 'quit' to exit.")
    print("=" * 70)
    print()
    
    conversation_messages = []
    
    while True:
        user_input = input("You: ").strip()
        
        if user_input.lower() in ['quit', 'exit', 'q']:
            print("\n👋 Goodbye!")
            break
        
        if not user_input:
            continue
        
        # Add user message
        conversation_messages.append(Message(role="user", content=user_input))
        
        # Get agent response
        print("\n🤖 Agent: ", end="", flush=True)
        
        try:
            # Run the agent
            response = primary_agent.run(messages=conversation_messages)
            
            # Print response
            if response.messages:
                for msg in response.messages:
                    print(msg.content)
                    conversation_messages.append(msg)
            else:
                print("No response")
        
        except Exception as e:
            print(f"Error: {e}")
        
        print()

if __name__ == "__main__":
    chat()
