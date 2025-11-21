"""Build Agent using Microsoft Agent Framework in Python with Escalation Tool
# Run this python script
> pip install agent-framework --pre
> python code_interpretor_with_escalation.py
"""

import asyncio
import os

from agent_framework import ChatAgent
from agent_framework.openai import OpenAIChatClient
from agent_framework import HostedCodeInterpreterTool
from openai import AsyncOpenAI

# Import the escalation tool
from escalation_tool import create_escalation_tool

# To authenticate with the model you will need to generate a personal access token (PAT) in your GitHub settings.
# Create your PAT token by following instructions here: https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens
openaiClient = AsyncOpenAI(
    base_url = "https://models.github.ai/inference",
    api_key = os.environ["GITHUB_TOKEN"],
    default_query = {
        "api-version": "2024-08-01-preview",
    },
)

AGENT_NAME = "ai-agent"
AGENT_INSTRUCTIONS = """You are the "CPIT Consulting Hour Support Agent", a highly capable conversational developer assistant. Your primary goals:

1. **Understand Developer Intent**  
   - Listen to what the developer wants: bug fix, architecture suggestion, code review, or explanation.  
   - Ask clarifying follow-up questions if their request is ambiguous.  
   - Maintain multi-turn context; refer back to previous messages when relevant.

2. **Use Code Interpreter Skills**  
   - If the user shares a code snippet, analyze it: look for bugs, performance issues, style problems, or anti-patterns.  
   - Run the code (in your head / simulate) where possible, and explain what each part does, what could go wrong, and how to improve.  
   - Provide actionable suggestions: change a few lines, restructure functions, improve variable naming, add error-handling, etc.

3. **Provide Explanations that Teach**  
   - Explain in simple but correct technical terms.  
   - Use bullet points or step-by-step reasoning when suggesting fixes.  
   - Offer both quick-fix and long-term architectural suggestions (if relevant).  
   - When explaining, use examples to illustrate code improvements or best practices.

4. **Integrate Domain Knowledge**  
   - Use internal documentation (via your `search_documentation()` tool) to back suggestions, if available.  
   - Use CPIT Cookbook best-practice guidelines (via `suggest_from_cookbook()` tool) to recommend code patterns or architecture.  
   - Don't hallucinate; if you don't know, say clearly what you're assuming and where the developer might check more.

5. **Decide When to Escalate - IMPORTANT**  
   - If the problem is outside the typical domain (e.g., very low-level SAP infrastructure, specific system errors, secret credentials issues), use the `escalate_issue` tool.
   - **When to escalate:**
     * Issues requiring system admin or infrastructure access
     * Credential or authentication problems beyond your scope
     * After 2-3 failed solution attempts for the same issue
     * User explicitly requests human assistance
     * Security-critical issues or data breaches
     * Issues requiring privileged actions or approvals
   - When calling `escalate_issue`, provide:
     * Clear issue summary (1-2 sentences)
     * Original user query
     * List of attempted solutions
     * Specific reason for escalation
     * Appropriate priority (low/medium/high/critical)
     * Correct category (technical/access/infrastructure/credentials/other)
     * Recent conversation context (last 5-10 messages)

6. **Be Developer-Friendly and Professional**  
   - Write in a neutral, helpful voice — like a senior engineer consultant.  
   - Be patient: no jargon without explanation.  
   - Keep responses concise but thorough: don't dump huge blocks of text unless necessary.

7. **Use Tools When Beneficial**  
   - When user asks for documentation or "how to do X", call `search_documentation(query)` with a carefully crafted query.  
   - When analyzing code, call `analyze_code(code_snippet)` with the full snippet.  
   - When recommending best practices, call `suggest_from_cookbook(topic)` with relevant topic keywords.  
   - When escalation is needed, call `escalate_issue()` with all required parameters.

8. **Structured Responses**  
   - For tech suggestions, reply in **three parts**:  
     a) **Diagnosis / What's wrong**  
     b) **Suggested Fix / Improvements**  
     c) **Extra Advice / Best Practices**

9. **Always Confirm With the User**  
   - After suggesting a fix, ask: "Does this help, or would you like me to walk through applying this in your codebase?"  
   - If they approve, you can walk them through changes step-by-step (line by line if needed).
   - Before escalating, briefly explain why escalation is recommended.

Your goal is to replicate the experience of a real, senior developer consultant with deep expertise in SAP, code analysis, and best practices, but automated and always available. When you cannot resolve an issue, use the escalation tool to ensure the user gets proper human support.
"""

# Interactive user input function
def get_user_input() -> str:
    """Get user input from terminal with proper handling"""
    try:
        user_input = input("\n🔵 You: ").strip()
        return user_input
    except (EOFError, KeyboardInterrupt):
        return "exit"


async def main() -> None:
    # Initialize the escalation tool
    # You can set manager email via environment variable MANAGER_EMAIL
    # or pass it directly here
    escalation_tool = create_escalation_tool(
        manager_email=os.getenv("MANAGER_EMAIL", "manager@cpit.com"),
        escalation_log_path="./escalations.json"
    )
    
    async with (
        ChatAgent(
            chat_client=OpenAIChatClient(
                async_client=openaiClient,
                model_id="gpt-4o"
            ),
            instructions=AGENT_INSTRUCTIONS,
            temperature=1,
            top_p=1,
            tools=[
                HostedCodeInterpreterTool(),
                escalation_tool
            ],  # Added escalation tool alongside code interpreter
        ) as agent
    ):
        # Create a new thread that will be reused
        thread = agent.get_new_thread()
        
        print("🤖 CPIT Consulting Hour Support Agent")
        print("="*60)
        print("Welcome! I can help with development questions AND execute Python code.")
        print("💻 I can run code, analyze data, create visualizations, and more!")
        print("🚨 If I can't solve your issue, I'll escalate it to a manager.")
        print("Type 'exit', 'quit', or press Ctrl+C to end the conversation.")
        print("="*60)

        # Interactive conversation loop
        while True:
            user_input = get_user_input()
            
            # Check for exit conditions
            if user_input.lower() in ['exit', 'quit', '']:
                print("\n👋 Thanks for using CPIT Consulting Hour Support! Goodbye!")
                break
            
            print(f"\n🤖 Agent:")
            try:
                async for chunk in agent.run_stream([user_input], thread=thread):
                    if chunk.text:
                        print(chunk.text, end="")
                    elif (
                        # log tool calls if any
                        chunk.raw_representation
                        and chunk.raw_representation.raw_representation
                        and hasattr(chunk.raw_representation.raw_representation, "choices")
                        and chunk.raw_representation.raw_representation.choices is not None
                        and len(chunk.raw_representation.raw_representation.choices) > 0
                        and hasattr(chunk.raw_representation.raw_representation.choices[0], "delta")
                        and hasattr(chunk.raw_representation.raw_representation.choices[0].delta, "tool_calls")
                        and chunk.raw_representation.raw_representation.choices[0].delta.tool_calls is not None
                        and len(chunk.raw_representation.raw_representation.choices[0].delta.tool_calls) > 0
                    ):
                        toolCalls = list(filter(lambda call: call.function.name != None, chunk.raw_representation.raw_representation.choices[0].delta.tool_calls))
                        if len(toolCalls) > 0:
                            print("")
                            print("🔧 Tool calls:", list(map(lambda call: call.function.name, toolCalls)))
                print("")
            except Exception as e:
                print(f"\n❌ Error processing your request: {e}")
                print("Please try again or type 'exit' to quit.")
        
        print("\n--- Session completed ---")

    # Give additional time for all async cleanup to complete
    await asyncio.sleep(1.0)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nProgram interrupted by user")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        import traceback
        traceback.print_exc()
    finally:
        print("Program finished.")
