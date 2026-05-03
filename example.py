from typing import Annotated, TypedDict
from langchain_openai import ChatOpenAI
from langchain_core.tools import tool
from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode

# --- 1. THE TOOLS (The LLM's Skillset) ---

@tool
def check_inventory(item_name: str):
    """
    Query the warehouse database for current stock levels.
    Use this ONLY when a user asks if a product is available or 
    how many units are left in the warehouse.
    """
    # Simulated database
    inventory = {"laptop": 5, "smartphone": 0, "headphones": 22}
    count = inventory.get(item_name.lower(), 0)
    return f"There are currently {count} units of {item_name} in stock."

@tool
def calculate_shipping_cost(weight_kg: float, destination: str):
    """
    Calculates shipping rates based on weight and region.
    DO NOT use this for local inventory checks.
    Use this when a user asks for a 'quote', 'shipping price', or 'delivery cost'.
    """
    rate = 5.0 if destination.lower() == "domestic" else 15.0
    cost = weight_kg * rate
    return f"Shipping to {destination} for {weight_kg}kg will cost ${cost:.2f}."

tools = [check_inventory, calculate_shipping_cost]

# --- 2. SETUP THE BRAIN ---

# The .bind_tools() method converts the docstrings into a JSON schema 
# that the LLM reads as part of its system instructions.
model = ChatOpenAI(model="gpt-4o", temperature=0).bind_tools(tools)

# --- 3. THE AGENT LOGIC (LangGraph) ---

class State(TypedDict):
    messages: Annotated[list, "The conversation history"]

def call_model(state: State):
    return {"messages": [model.invoke(state["messages"])]}

def should_continue(state: State):
    last_message = state["messages"][-1]
    return "tools" if last_message.tool_calls else END

# Define Graph
workflow = StateGraph(State)
workflow.add_node("agent", call_model)
workflow.add_node("tools", ToolNode(tools))

workflow.add_edge(START, "agent")
workflow.add_conditional_edges("agent", should_continue)
workflow.add_edge("tools", "agent")

app = workflow.compile()

# --- 4. DEMONSTRATION ---

print("--- SCENARIO 1: Inventory Question ---")
for chunk in app.stream({"messages": [("user", "Do we have any smartphones left?")]}):
    print(chunk)

print("\n--- SCENARIO 2: Shipping Question ---")
for chunk in app.stream({"messages": [("user", "How much to ship a 10kg box to London?")]}):
    print(chunk)


import asyncio
from langchain_mcp_adapters.client import MultiServerMCPClient  
from langchain.agents import create_agent

async def main():
    # --- BENEFIT: ABSTRACTION ---
    # The agent doesn't care HOW the tool works (Local vs HTTP). 
    # It only cares about the MCP interface.
    client = MultiServerMCPClient({
        "math": {
            "transport": "stdio",
            "command": "python",
            "args": ["math_server.py"], # Logic lives in an isolated server
        },
        "weather": {
            "transport": "http",
            "url": "http://localhost:8000/mcp", # Remote capability shared by anyone
        },
        "notion": {
            "transport": "http",
            "url": "https://mcp.notion.com/v1", # Easily add a 3rd, 4th, or 50th tool
        }
    })

    # --- BENEFIT: DYNAMIC DISCOVERY (M+N Solution) ---
    # We "discover" tools instead of writing them.
    # If the Math server adds a 'calculate_tax' function, the Agent gets it instantly 
    # without a single line of code change here.
    tools = await client.get_tools()
    
    agent = create_agent("claude-3-5-sonnet", tools)

    # The Agent acts as a high-level orchestrator
    resp = await agent.ainvoke({"messages": [{"role": "user", "content": "Calculate my tax and save to Notion"}]})
    print(resp)

if __name__ == "__main__":
    asyncio.run(main())


import requests
from langchain_core.tools import tool
from langchain.agents import create_agent

# --- TOOL 1: Weather (Manual) ---
@tool
def weather_tool(city: str):
    """Fetches weather. Note the hardcoded Auth and URL."""
    headers = {"Authorization": "Bearer WEATHER_SECRET"}
    resp = requests.get(f"http://api.weather.local/v1/{city}", headers=headers)
    return resp.json()

# --- TOOL 2: Notion (The "Add Notion" Problem) ---
@tool
def create_notion_task(title: str, due_date: str):
    """
    Creates a task in Notion. 
    ISSUE: You are now writing 'Integration Code' inside your 'Agent Script'.
    """
    # Boilerplate: Auth and Headers
    headers = {
        "Authorization": "Bearer NOTION_SECRET",
        "Notion-Version": "2022-06-28",
        "Content-Type": "application/json"
    }
    # Boilerplate: Hardcoded Database Schema logic
    payload = {
        "parent": {"database_id": "99f82..."},
        "properties": {
            "Name": {"title": [{"text": {"content": title}}]},
            "Date": {"date": {"start": due_date}}
        }
    }
    # Boilerplate: Network error handling
    try:
        resp = requests.post("https://api.notion.com/v1/pages", headers=headers, json=payload)
        resp.raise_for_status()
        return "Task Created Successfully"
    except Exception as e:
        return f"Failed to create task: {str(e)}"

# --- THE M x N BOTTLE NECK ---
# 1. If you add 10 tools, you have 100+ lines of headers/requests code here.
# 2. If you change from Claude to a model that expects 'Strict' JSON schemas, 
#    you might have to rewrite these docstrings or parameter definitions.
tools = [weather_tool, create_notion_task]
agent = create_agent("claude-3-5-sonnet", tools)

from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain.agents import create_agent

async def main():
    # 1. Connect to the 'Standard' interface
    client = MultiServerMCPClient({
        "corp_tools": {"transport": "http", "url": "http://mcp-server.local/mcp"}
    })
    
    # 2. Tools are in a 'Universal' format here
    universal_tools = await client.get_tools()

    # 3. SCHEMA NORMALIZATION IN ACTION:
    # The Adapter sees 'claude' and formats tools for Anthropic's 'input_schema'
    agent_claude = create_agent("anthropic:claude-3-5-sonnet", universal_tools)
    
    # The Adapter sees 'gpt-4' and formats the SAME tools for OpenAI's 'functions'
    agent_gpt = create_agent("openai:gpt-4o", universal_tools)

    # SUCCESS: The developer never wrote a single line of schema-specific code.
