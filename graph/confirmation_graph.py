"""
Confirmation graph for the booking agent. 
This graph is responsible for confirming the booking details with the user before finalizing the booking.
"""


from langgraph.graph import StateGraph, MessagesState, START
from langgraph.prebuilt import ToolNode, tools_condition
from agents.confirmation_agent import create_confirmation_node
from tools.mcp_tools import get_gmail_tools, get_mcp_client

async def build_confirmation_graph():
    client = get_mcp_client()
    gmail_tools = await get_gmail_tools(client)

    if not gmail_tools:
        raise RuntimeError("No Gmail tools found in MCP server. Please check your MCP configuration and ensure Gmail tools are available.")
    confirmation_node, tools = create_confirmation_node(gmail_tools)

    builder = StateGraph(MessagesState)
    builder.add_node("confirmation_agent", confirmation_node)
    builder.add_node("tools", ToolNode(tools))

    builder.add_edge(START, "confirmation_agent")   
    builder.add_conditional_edges("confirmation_agent", tools_condition)
    builder.add_edge("tools", "confirmation_agent")

    confirmation_graph = builder.compile()
    return confirmation_graph, client
