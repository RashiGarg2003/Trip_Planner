from langgraph.graph import StateGraph, END
from graph.state import TripState

from agents.planner import planner_agent
from agents.weather_agent import weather_agent
from agents.destination_agent import destination_agent
from agents.transport_agent import transport_agent
from agents.budget_agent import budget_agent
from agents.itinerary_agent import itinerary_agent


# ✅ -------------------------------------
# 🔥 ROUTER: decides first step after planner
# ✅ -------------------------------------
def route_agents(state: dict):
    # ✅ If clarification needed → stop execution
    if state.get("need_clarification"):
        return "end"

    agents = state.get("agents_to_call", [])

    if not agents:
        return "itinerary"

    return agents[0]  # first agent


# ✅ -------------------------------------
# 🔥 NEXT AGENT LOGIC (dynamic chaining)
# ✅ -------------------------------------
# def next_agent(state: dict):
#     agents = state.get("agents_to_call", [])

#     print("--------------------")
#     print("CURRENT:", state.get("current_agent"))
#     print("AGENTS REMAINING:", agents)

#     if not agents:
#         print("NEXT: itinerary")
#         print("--------------------")
#         return "itinerary"

#     next_step = agents[0]

#     print("NEXT:", next_step)
#     print("--------------------")

#     return next_step

def next_agent(state: dict):
    agents = state.get("agents_to_call", [])

    print("--------------------")
    print("CURRENT:", state.get("current_agent"))
    print("AGENTS REMAINING:", agents)

    if not agents:
        print("NEXT: itinerary")
        print("--------------------")
        return "itinerary"

    next_step = agents[0]

    print("NEXT:", next_step)
    print("--------------------")

    return next_step
 

# ✅ -------------------------------------
# 🔥 BUILD GRAPH
# ✅ -------------------------------------
def build_graph():
    graph = StateGraph(TripState)

    # ✅ Nodes
    graph.add_node("planner", planner_agent)
    graph.add_node("weather", weather_agent)
    graph.add_node("destination", destination_agent)
    graph.add_node("transport", transport_agent)
    graph.add_node("budget", budget_agent)
    graph.add_node("itinerary", itinerary_agent)

    # ✅ Entry
    graph.set_entry_point("planner")

    # ✅ Planner → dynamic routing
    graph.add_conditional_edges(
    "planner",
    route_agents,
    {
        "weather": "weather",
        "destination": "destination",
        "transport": "transport",   # ✅ ADD THIS
        "budget": "budget",
        "itinerary": "itinerary",
        "end": END
    }
)

    # ✅ Dynamic chaining for each agent
    graph.add_conditional_edges(
    "weather",
    next_agent,
    {
        "weather": "weather",           # ✅ ADD THIS
        "destination": "destination",
        "transport": "transport",
        "budget": "budget",
        "itinerary": "itinerary"
    }
)


    graph.add_conditional_edges(
    "destination",
    next_agent,
    {
        "weather": "weather",           # already there ✅
        "destination": "destination",   # ✅ ADD THIS
        "transport": "transport",
        "budget": "budget",
        "itinerary": "itinerary"
    }
)
    graph.add_conditional_edges(
    "transport",
    next_agent,
    {
        "weather": "weather",
        "destination": "destination",
        "transport": "transport",       # ✅ ADD THIS
        "budget": "budget",
        "itinerary": "itinerary"
    }
)


    graph.add_conditional_edges(
    "budget",
    next_agent,
    {
        "weather": "weather",
        "destination": "destination",
        "transport": "transport",
        "budget": "budget",             # ✅ ADD THIS
        "itinerary": "itinerary"
    }
)

    # ✅ Final step
    graph.add_edge("itinerary", END)

    return graph.compile()


# ✅ Create graph instance
graph = build_graph()

# ✅ Optional: visualize
graph.get_graph().draw_mermaid_png(output_file_path="graph_diagram.png")
