"""
Fleet Operations AI Agent - Streamlit App
--------------------------------------------
Chat interface for the tool-calling fleet agent. Ask natural-language
questions and watch the agent decide which tools to call (database query,
fuel cost calculation, maintenance check) to answer them.

Requires an OpenAI API key.

Author: Mohammed Aman
Run locally with: streamlit run app.py
"""

import os
import streamlit as st

st.set_page_config(page_title="Fleet AI Agent", page_icon="🤖", layout="wide")

st.title("🤖 Fleet Operations AI Agent")
st.caption(
    "Ask questions about fleet performance, driver stats, fuel costs, or "
    "vehicle maintenance. This agent reasons about which tool(s) to use "
    "and shows its work -- not just a chatbot, an agent that takes actions."
)

st.sidebar.header("Setup")
api_key = st.sidebar.text_input(
    "OpenAI API Key", type="password",
    help="Get one at platform.openai.com/api-keys"
)
if api_key:
    os.environ["OPENAI_API_KEY"] = api_key

st.sidebar.markdown("---")
st.sidebar.markdown(
    "**Available tools this agent can use:**\n"
    "- 🗄️ Query the fleet database (vehicles, drivers, deliveries)\n"
    "- ⛽ Calculate fuel costs for a trip\n"
    "- 🔧 Check vehicle maintenance status\n\n"
    "**Example questions:**\n"
    "- Which route had the most deliveries?\n"
    "- Is VH-1003 due for maintenance?\n"
    "- What's the fuel cost for a 40km trip at 8 km/L?\n"
    "- Which driver has the highest safety score, and is their assigned "
    "vehicle due for service?"
)

if not os.path.exists("fleet.db"):
    st.error(
        "Database not found. Run `python3 create_database.py` first "
        "to generate the sample fleet database."
    )
    st.stop()

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

for msg in st.session_state.chat_history:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])
        if msg.get("tool_calls"):
            with st.expander("🔧 Tools used to answer this"):
                for tc in msg["tool_calls"]:
                    st.code(f"{tc['tool']}({tc['args']})", language="python")

question = st.chat_input("Ask about fleet operations...")

if question:
    if not api_key:
        st.warning("Enter your OpenAI API key in the sidebar first.")
    else:
        st.session_state.chat_history.append({"role": "user", "content": question})
        with st.chat_message("user"):
            st.write(question)

        with st.chat_message("assistant"):
            with st.spinner("Reasoning and calling tools..."):
                try:
                    from agent import build_agent, ask_agent
                    agent = build_agent()
                    result = ask_agent(agent, question)

                    st.write(result["answer"])
                    if result["tool_calls"]:
                        with st.expander("🔧 Tools used to answer this"):
                            for tc in result["tool_calls"]:
                                st.code(f"{tc['tool']}({tc['args']})", language="python")

                    st.session_state.chat_history.append({
                        "role": "assistant",
                        "content": result["answer"],
                        "tool_calls": result["tool_calls"],
                    })
                except Exception as e:
                    st.error(f"Error: {e}")

st.markdown("---")
st.caption(
    "Built by Mohammed Aman | Portfolio project demonstrating agentic AI "
    "with LangChain tool-calling, SQL database integration, and multi-step reasoning"
)
