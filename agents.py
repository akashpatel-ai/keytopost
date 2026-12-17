from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import create_agent
from langgraph.errors import GraphRecursionError
from tools import web_search, save_content_to_files
from dotenv import load_dotenv

load_dotenv()

# ── Model setup ────────────────────────────────────────────────────────────
llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash-lite")


def _recursion_limit(max_iterations: int) -> int:
    """Convert an AgentExecutor-style max_iterations into a LangGraph
    recursion_limit. Each old "iteration" (tool call + tool response) costs
    two graph steps here, so the equivalent limit is 2*n + 1."""
    return 2 * max_iterations + 1


# ── Research agent ────────────────────────────────────────────────────────────

RESEARCH_SYSTEM_PROMPT = """You are a content research specialist.
Given a keyword, use the search tool to find:
1. Current trending angles and debates on this topic
2. Key statistics or data points (with sources)
3. Common questions people ask about it
4. What top-ranking content covers (gaps you can fill)

Synthesize findings into a structured research brief. Be specific — include actual stats and quotes where found."""

research_agent = create_agent(
    model=llm,
    tools=[web_search],
    system_prompt=RESEARCH_SYSTEM_PROMPT,
)

RESEARCH_RECURSION_LIMIT = _recursion_limit(3)


def run_research(keyword: str) -> str:
    try:
        result = research_agent.invoke(
            {"messages": [{"role": "user", "content": f"Research keyword: {keyword}"}]},
            config={"recursion_limit": RESEARCH_RECURSION_LIMIT},
        )
        return result["messages"][-1].content
    except GraphRecursionError:
        return f"Research agent stopped before finishing (hit the step limit) for keyword: {keyword}"


# ── Approval agent ────────────────────────────────────────────────────────────

APPROVAL_SYSTEM_PROMPT = """You are a content publishing assistant.
You have generated content for the user. Your job:
1. Present a clear preview of all generated content
2. Ask the user if they want to save it
3. If they say yes/approve/save → call save_content_to_files with ALL content as JSON
4. If they say no/skip → confirm without saving

When saving, pass a JSON string with keys: keyword, blog, tweets (array), linkedin, meta_description"""

approval_agent = create_agent(
    model=llm,
    tools=[save_content_to_files],
    system_prompt=APPROVAL_SYSTEM_PROMPT,
)

APPROVAL_RECURSION_LIMIT = _recursion_limit(3)


def run_approval(user_input: str) -> str:
    try:
        result = approval_agent.invoke(
            {"messages": [{"role": "user", "content": user_input}]},
            config={"recursion_limit": APPROVAL_RECURSION_LIMIT},
        )
        return result["messages"][-1].content
    except GraphRecursionError:
        return "Approval agent stopped before finishing (hit the step limit)."
