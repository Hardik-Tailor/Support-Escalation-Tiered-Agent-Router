# SupportEscalation: Tiered Agent Router

Two-tier support system: a fast Tier-1 LangChain **chain** answers common questions;
when its self-reported confidence is low, a LangGraph supervisor hands the full
conversation off to a Tier-2 LangChain **agent** (with tool use) for a deeper answer.

## Project structure

```
support-escalation-router/
├── app.py              # Streamlit chat UI (run this)
├── config.py            # model names + confidence threshold
├── tier1_chain.py        # Tier-1: simple prompt | llm | parser chain
├── tier2_agent.py         # Tier-2: LangChain tool-calling agent
├── router_graph.py         # LangGraph: routes tier1 -> tier2 based on confidence
├── logger.py                # CSV logging of which tier resolved each query
├── logs/resolution_log.csv    # auto-created on first run
├── requirements.txt
├── .env.example
└── .gitignore
```

## How the routing works

1. Every message first goes to `tier1_node`, which asks `llama-3.1-8b-instant`
   to answer AND self-report a confidence score (0-100) as JSON.
2. `route_decision` checks that score against `CONFIDENCE_THRESHOLD` (default `70`)
   in `config.py`.
   - **High confidence** -> answer is returned immediately, logged as `tier1`.
   - **Low confidence** -> full chat history + Tier-1's attempt are handed to
     `tier2_node`, which runs an `openai/gpt-oss-120b` LangChain agent (built with
     `create_agent`, LangChain 1.0's replacement for the old `AgentExecutor` /
     `create_tool_calling_agent`, with an `escalation_notes` tool) to produce the
     final answer, logged as `tier2`.
3. Because the entire `history` (list of `HumanMessage`/`AIMessage`) is passed
   into the graph state and forwarded to Tier-2, the user never has to repeat
   themselves on handoff.

## Setup

```bash
cd support-escalation-router
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env           # then paste your real GROQ_API_KEY into .env
streamlit run app.py
```

Get a free API key at https://console.groq.com/keys

## Tuning

- Change `CONFIDENCE_THRESHOLD` in `config.py` to make escalation more/less aggressive.
- Add more tools to `tier2_agent.py`'s `tools` list to give Tier-2 more capability.
- Check `logs/resolution_log.csv` any time for the raw per-query log, or view
  live counts in the Streamlit sidebar.

## Models used (Groq)

| Tier | Model | Reason |
|---|---|---|
| 1 | `llama-3.1-8b-instant` | ~560 tok/s, cheapest — good for fast simple answers |
| 2 | `openai/gpt-oss-120b` | Groq's flagship reasoning model, strong tool-use support |
