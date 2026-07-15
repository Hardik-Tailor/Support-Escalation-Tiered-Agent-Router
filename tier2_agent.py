from langchain_groq import ChatGroq
from langchain.agents import create_agent
from langchain.tools import tool
from langchain_core.messages import HumanMessage

from config import GROQ_API_KEY, TIER2_MODEL

llm = ChatGroq(model=TIER2_MODEL, api_key=GROQ_API_KEY, temperature=0.3)


@tool
def escalation_notes(topic: str) -> str:
    """Look up internal troubleshooting notes for a support topic
    (e.g. 'refund', 'login', 'billing')."""
    knowledge_base = {
        "refund": "Refunds take 5-7 business days after approval. Orders above $500 need manager sign-off.",
        "login": "Ask the user to clear cache/cookies first. If it persists, check if the account is flagged for security review.",
        "billing": "Check the billing dashboard for duplicate charges. Escalate to finance if the discrepancy is over $50.",
    }
    for key, value in knowledge_base.items():
        if key in topic.lower():
            return value
    return "No specific internal notes found for this topic. Use general best judgment."


tools = [escalation_notes]

SYSTEM_PROMPT = (
    "You are a Tier-2 senior support specialist. A Tier-1 agent could not confidently "
    "resolve this issue and escalated it to you. Use the full conversation history and "
    "the escalation_notes tool when relevant. Give one clear, complete, final answer."
)

# create_agent builds a LangGraph-based tool-calling agent (the current
# replacement for the old AgentExecutor / create_tool_calling_agent combo).
agent = create_agent(model=llm, tools=tools, system_prompt=SYSTEM_PROMPT)


def run_tier2(question: str, tier1_answer: str, history: list) -> str:
    handoff_message = HumanMessage(
        content=f"{question}\n\n(For context, Tier-1's earlier attempt was: {tier1_answer})"
    )
    result = agent.invoke({"messages": [*history, handoff_message]})
    return result["messages"][-1].content
