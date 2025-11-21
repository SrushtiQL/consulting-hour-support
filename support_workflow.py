"""Support Workflow - Single Primary Agent with Escalation Tool"""

from agent_framework import WorkflowBuilder
from primary_agent import primary_agent

# Build workflow: Just the primary agent with escalation tool built-in
# The Agent Framework DevUI automatically maintains conversation sessions
# Each message you send continues the same conversation context
support_workflow = (
    WorkflowBuilder()
    .set_start_executor(primary_agent)
    .build()
)
