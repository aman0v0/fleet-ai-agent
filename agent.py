"""
Fleet Operations AI Agent
---------------------------
A LangChain tool-calling agent that answers fleet/logistics questions by
reasoning about which tool(s) to use, calling them, and synthesizing a
final answer -- rather than just retrieving text (as in a basic RAG system).

This demonstrates "agentic AI": the model decides HOW to answer, not just
WHAT to retrieve. For example, asked "Is VH-1003 due for maintenance and
what would a 40km trip cost?", the agent will call BOTH the maintenance
tool AND the fuel cost tool, then combine the results into one answer.

Requires an OpenAI API key (OPENAI_API_KEY environment variable).

Author: Mohammed Aman
"""

import os
from langchain_openai import ChatOpenAI
from langchain.agents import create_agent

from tools import ALL_TOOLS

SYSTEM_PROMPT = """You are a Fleet Operations Assistant for a logistics company
based in Riyadh, Saudi Arabia. You have access to tools that let you query a
real fleet database, calculate fuel costs, and check vehicle maintenance status.

Rules:
1. Use tools whenever a question requires actual data -- don't guess numbers.
2. If a question has multiple parts, use multiple tools as needed and combine
   the results into one clear answer.
3. If a tool returns an error or no data, tell the user plainly rather than
   making something up.
4. Keep answers concise and business-relevant, as if reporting to a
   Fleet Manager.
"""


def build_agent(model="gpt-4o-mini"):
    """
    Build and return a LangChain tool-calling agent wired up with the
    fleet tools (database query, fuel cost calculator, maintenance checker).
    """
    llm = ChatOpenAI(model=model, temperature=0)
    agent = create_agent(llm, ALL_TOOLS, system_prompt=SYSTEM_PROMPT)
    return agent


def ask_agent(agent, question):
    """
    Send a question to the agent and return the final text answer,
    along with the sequence of tool calls it made (for transparency/debugging).
    """
    result = agent.invoke({"messages": [{"role": "user", "content": question}]})

    messages = result["messages"]
    final_answer = messages[-1].content

    tool_calls_made = []
    for msg in messages:
        if hasattr(msg, "tool_calls") and msg.tool_calls:
            for tc in msg.tool_calls:
                tool_calls_made.append({"tool": tc["name"], "args": tc["args"]})

    return {"answer": final_answer, "tool_calls": tool_calls_made}


if __name__ == "__main__":
    if not os.environ.get("OPENAI_API_KEY"):
        print("Set OPENAI_API_KEY environment variable before running this.")
        print("Example: export OPENAI_API_KEY='sk-...'")
        exit(1)

    agent = build_agent()

    test_questions = [
        "Which route had the most deliveries in the database?",
        "Is vehicle VH-1003 due for maintenance, and what would it cost in fuel "
        "to send it on a 40km route if it gets 8 km per liter?",
    ]

    for q in test_questions:
        print(f"\nQuestion: {q}")
        result = ask_agent(agent, q)
        print(f"Tool calls made: {result['tool_calls']}")
        print(f"Answer: {result['answer']}")
