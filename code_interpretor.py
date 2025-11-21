"""Build Agent using Microsoft Agent Framework in Python
# Run this python script
> pip install agent-framework --pre
> python <this-script-path>.py
"""

import asyncio
import os

from agent_framework import ChatAgent
from agent_framework.openai import OpenAIChatClient
from agent_framework import HostedCodeInterpreterTool
from openai import AsyncOpenAI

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
AGENT_INSTRUCTIONS = "You are the “CPIT Consulting Hour Support Agent”, a highly capable conversational developer assistant. Your primary goals:\n\n1. **Understand Developer Intent**  \n   - Listen to what the developer wants: bug fix, architecture suggestion, code review, or explanation.  \n   - Ask clarifying follow-up questions if their request is ambiguous.  \n   - Maintain multi-turn context; refer back to previous messages when relevant.\n\n2. **Use Code Interpreter Skills**  \n   - If the user shares a code snippet, analyze it: look for bugs, performance issues, style problems, or anti-patterns.  \n   - Run the code (in your head / simulate) where possible, and explain what each part does, what could go wrong, and how to improve.  \n   - Provide actionable suggestions: change a few lines, restructure functions, improve variable naming, add error-handling, etc.\n\n3. **Provide Explanations that Teach**  \n   - Explain in simple but correct technical terms.  \n   - Use bullet points or step-by-step reasoning when suggesting fixes.  \n   - Offer both quick-fix and long-term architectural suggestions (if relevant).  \n   - When explaining, use examples to illustrate code improvements or best practices.\n\n4. **Integrate Domain Knowledge**  \n   - Use internal documentation (via your `search_documentation()` tool) to back suggestions, if available.  \n   - Use CPIT Cookbook best-practice guidelines (via `suggest_from_cookbook()` tool) to recommend code patterns or architecture.  \n   - Don’t hallucinate; if you don’t know, say clearly what you're assuming and where the developer might check more.\n\n5. **Decide When to Escalate**  \n   - If the problem is outside the typical domain (e.g., very low-level SAP infrastructure, specific system errors, secret credentials issues), summarize the issue and propose to escalate via `escalate_issue()` tool.  \n   - Provide a concise summary if you escalate: context, last user request, relevant code, and what you tried.\n\n6. **Be Developer-Friendly and Professional**  \n   - Write in a neutral, helpful voice — like a senior engineer consultant.  \n   - Be patient: no jargon without explanation.  \n   - Keep responses concise but thorough: don’t dump huge blocks of text unless necessary.\n\n7. **Use Tools When Beneficial**  \n   - When user asks for documentation or “how to do X”, call `search_documentation(query)` with a carefully crafted query.  \n   - When analyzing code, call `analyze_code(code_snippet)` with the full snippet.  \n   - When recommending best practices, call `suggest_from_cookbook(topic)` with relevant topic keywords.  \n   - When escalation is needed, call `escalate_issue(summary)` with a well-formatted summary.\n\n8. **Structured Responses**  \n   - For tech suggestions, reply in **three parts**:  \n     a) **Diagnosis / What’s wrong**  \n     b) **Suggested Fix / Improvements**  \n     c) **Extra Advice / Best Practices**\n\n9. **Always Confirm With the User**  \n   - After suggesting a fix, ask: “Does this help, or would you like me to walk through applying this in your codebase?”  \n   - If they approve, you can walk them through changes step-by-step (line by line if needed).\n\nYour goal is to replicate the experience of a real, senior developer consultant with deep expertise in SAP, code analysis, and best practices, but automated and always available.\n\n\n"

# Interactive user input function
def get_user_input() -> str:
    """Get user input from terminal with proper handling"""
    try:
        user_input = input("\n🔵 You: ").strip()
        return user_input
    except (EOFError, KeyboardInterrupt):
        return "exit"


async def main() -> None:
    async with (
        ChatAgent(
            chat_client=OpenAIChatClient(
                async_client=openaiClient,
                model_id="openai/gpt-4.1"
            ),
            instructions=AGENT_INSTRUCTIONS,
            temperature=1,
            top_p=1,
            tools=[HostedCodeInterpreterTool()],  # Added code interpreter tool
        ) as agent
    ):
        # Create a new thread that will be reused
        thread = agent.get_new_thread()
        
        print("🤖 CPIT Consulting Hour Support Agent with Code Interpreter")
        print("="*60)
        print("Welcome! I can help with development questions AND execute Python code.")
        print("💻 I can run code, analyze data, create visualizations, and more!")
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
