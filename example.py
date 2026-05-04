from typing import Annotated, TypedDict
from langchain_openai import ChatOpenAI
from langchain_core.tools import tool
from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode
from langchain_groq import ChatGroq
from dotenv import load_dotenv
from langgraph.graph.message import add_messages
import os

load_dotenv() 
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
# model = ChatOpenAI(model="gpt-4o", temperature=0).bind_tools(tools)

model = ChatGroq(
    model="llama-3.1-8b-instant",  # or "mixtral-8x7b-32768"
    temperature=0
).bind_tools(tools)



# --- 3. THE AGENT LOGIC (LangGraph) ---

class State(TypedDict):
    messages: Annotated[list, add_messages]
    tool_called: bool

def call_model(state: State):
    response = model.invoke(state["messages"])
    return {"messages": [response]}          # <-- remove tool_called from here

def run_tools(state: State):
    # Run the tools, then latch tool_called = True
    result = ToolNode(tools).invoke(state)
    result["tool_called"] = True             # <-- set it AFTER tools run
    return result

def should_continue(state: State):
    last_message = state["messages"][-1]
    # Allow tool call only if tools haven't run yet
    if last_message.tool_calls and not state.get("tool_called", False):
        return "tools"
    return END

# Define Graph
workflow = StateGraph(State)
workflow.add_node("agent", call_model)
workflow.add_node("tools", run_tools)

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
