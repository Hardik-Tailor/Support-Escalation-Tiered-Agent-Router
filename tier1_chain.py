import json

from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

from config import GROQ_API_KEY, TIER1_MODEL

llm = ChatGroq(model=TIER1_MODEL, api_key=GROQ_API_KEY, temperature=0)

TIER1_PROMPT = ChatPromptTemplate.from_messages([
    ("system",
     "You are a Tier-1 customer support agent. Answer ONLY simple, common questions "
     "(greetings, general how-tos, basic FAQs). If the question is technical, needs "
     "account-specific data, or you are not fully sure, still give your best short "
     "answer but LOWER your confidence score.\n\n"
     "Respond with ONLY valid JSON, no extra text, in this exact format:\n"
     '{{"answer": "<your answer>", "confidence": <integer 0-100>}}'),
    ("human", "Conversation so far:\n{history}\n\nUser question: {question}"),
])

chain = TIER1_PROMPT | llm | StrOutputParser()


def run_tier1(question: str, history: str = "") -> tuple[str, int]:
    """Returns (answer, confidence_0_to_100)."""
    raw = chain.invoke({"question": question, "history": history})

    cleaned = raw.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.strip("`")
        cleaned = cleaned.replace("json", "", 1).strip()

    try:
        data = json.loads(cleaned)
        answer = str(data.get("answer", "")).strip()
        confidence = int(data.get("confidence", 0))
    except (json.JSONDecodeError, ValueError):
        # Model didn't return clean JSON -> treat as low confidence, escalate
        answer = raw.strip()
        confidence = 40

    return answer, confidence
