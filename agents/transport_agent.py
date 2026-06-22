# from services.llm import call_gemini


# def transport_agent(state: dict) -> dict:
#     # ✅ VERY IMPORTANT for workflow chaining
#     state["current_agent"] = "transport"

#     warnings = state.get("warnings", [])

#     place = state.get("trip_place", "")
#     days = state.get("trip_days", 3)
#     style = state.get("trip_style", "general")
#     budget = state.get("trip_budget", 0)
#     budget_preference = state.get("budget_preference", "")

#     # ✅ Safety check
#     if not place:
#         warnings.append("No destination provided for transport planning.")
#         state["transport_info"] = "Transport details not available."
#         state["warnings"] = warnings
#         return state

#     # ✅ Decide transport recommendation based on budget/preference
#     if budget_preference == "minimum feasible budget" or budget <= 0:
#         intercity_transport = (
#             "Use the most economical available transport option such as train, bus, "
#             "shared cab, or low-cost public transport depending on availability."
#         )
#         local_transport = (
#             "Prefer public transport, shared autos/cabs, walking for nearby places, "
#             "or rented two-wheelers where safe and allowed."
#         )
#         cost_note = (
#             "Since the user requested minimum feasible budget, transport should be planned "
#             "using the lowest practical travel options."
#         )

#     elif budget < 10000:
#         intercity_transport = (
#             "Prefer budget transport options such as train, bus, or low-cost shared travel."
#         )
#         local_transport = (
#             "Use public transport, shared rides, or walking for short distances."
#         )
#         cost_note = "Budget is limited, so avoid expensive private transfers."

#     elif budget < 30000:
#         intercity_transport = (
#             "Use a balanced mix of train, bus, economy flights, or private cab only when needed."
#         )
#         local_transport = (
#             "Use local taxis, public transport, rented vehicles, or app-based cabs."
#         )
#         cost_note = "Moderate budget allows some comfort while controlling cost."

#     else:
#         intercity_transport = (
#             "Flights, private cabs, premium trains, or comfortable bus options can be considered."
#         )
#         local_transport = (
#             "Private cab, app-based taxis, rental vehicles, or guided transport can be used."
#         )
#         cost_note = "Budget seems flexible, so comfort and time-saving options can be prioritized."

#     # ✅ Travel style based tip
#     if style == "solo":
#         style_tip = "For solo travel, prefer safe, well-reviewed, and easily available transport options."
#     elif style == "couple":
#         style_tip = "For couple travel, balance comfort, safety, and cost while choosing transport."
#     elif style == "family":
#         style_tip = "For family travel, prefer reliable and comfortable transport with less walking and fewer transfers."
#     elif style == "friends group":
#         style_tip = "For friends group travel, shared cabs or rented vehicles can be cost-effective."
#     else:
#         style_tip = "Choose transport based on comfort, safety, time, and budget."

#     # ✅ Final transport summary
#     transport_summary = f"""
# Transport Plan for {place}

# Trip Duration: {days} days
# Travel Style: {style}

# How to Reach:
# - {intercity_transport}

# Local Transport:
# - {local_transport}

# Estimated Cost Strategy:
# - {cost_note}

# Time-Saving Tips:
# - Stay near the main sightseeing area to reduce daily travel time.
# - Group nearby attractions together on the same day.
# - Avoid peak-hour travel where possible.
# - Book long-distance transport in advance if prices increase closer to travel dates.

# Style-Based Suggestion:
# - {style_tip}
# """

#     state["transport_info"] = transport_summary.strip()
#     state["warnings"] = warnings

#     agents = state.get("agents_to_call", [])
#     state["agents_to_call"] = [a for a in agents if a != "transport"]

#     return state
from services.serper_service import search_serper


def transport_agent(state: dict) -> dict:
    print("running transport agent using Serper")

    # ✅ VERY IMPORTANT for workflow chaining
    state["current_agent"] = "transport"

    warnings = state.get("warnings", [])

    place = state.get("trip_place", "")
    days = state.get("trip_days", 3)
    style = state.get("trip_style", "general")
    budget = state.get("trip_budget", 0)
    budget_preference = state.get("budget_preference", "")

    # ✅ Safety check
    if not place:
        warnings.append("No destination provided for transport planning.")
        state["transport_info"] = "Transport details not available."
        state["warnings"] = warnings

        # ✅ Mark transport agent as completed
        agents = state.get("agents_to_call", [])
        state["agents_to_call"] = [a for a in agents if a != "transport"]

        return state

    # ✅ Serper search queries
    reach_query = f"how to reach {place} by flight train bus travel guide"
    local_query = f"local transport options in {place} for tourists"
    cost_query = f"transport cost in {place} tourist local travel"

    reach_data = search_serper(reach_query, num_results=3)
    local_data = search_serper(local_query, num_results=3)
    cost_data = search_serper(cost_query, num_results=3)

    # ✅ Helper function to format Serper results
    def format_results(title: str, data: dict) -> str:
        if "error" in data:
            return f"{title}:\n- Live search data not available.\n"

        results = data.get("organic", [])

        if not results:
            return f"{title}:\n- No search results found.\n"

        text = f"{title}:\n"

        for i, result in enumerate(results[:3], start=1):
            result_title = result.get("title", "No title")
            snippet = result.get("snippet", "No description available")
            link = result.get("link", "")

            text += f"{i}. {result_title}\n"
            text += f"   {snippet}\n"

            if link:
                text += f"   Source: {link}\n"

            text += "\n"

        return text

    # ✅ Budget-based transport recommendation
    if budget_preference == "minimum feasible budget" or budget <= 0:
        transport_strategy = """
Recommended Strategy:
- Prefer the cheapest practical transport options.
- Use public transport, shared rides, buses, trains, or walking where possible.
- Avoid private taxis unless required for safety or convenience.
- Stay near major attractions to reduce daily travel cost.
"""
    elif budget < 10000:
        transport_strategy = """
Recommended Strategy:
- Use budget-friendly transport such as buses, trains, shared taxis, or public transport.
- Avoid expensive private transfers.
- Plan routes in advance to avoid unnecessary travel.
"""
    elif budget < 30000:
        transport_strategy = """
Recommended Strategy:
- Use a balanced mix of public transport, app-based taxis, rental vehicles, or economy transfers.
- Choose comfort where needed but avoid unnecessary premium transport.
"""
    else:
        transport_strategy = """
Recommended Strategy:
- Private cabs, flights, premium trains, rental vehicles, or guided transfers can be considered.
- Prioritize comfort and time-saving routes where useful.
"""

    # ✅ Travel-style recommendation
    if style == "solo":
        style_tip = "For solo travel, prefer safe, well-reviewed, and easily available transport options."
    elif style == "couple":
        style_tip = "For couple travel, balance comfort, privacy, safety, and cost."
    elif style == "family":
        style_tip = "For family travel, prefer reliable transport with fewer transfers and less walking."
    elif style == "friends group":
        style_tip = "For a friends group, shared cabs or rented vehicles may be economical and convenient."
    else:
        style_tip = "Choose transport based on safety, time, comfort, and budget."

    # ✅ Final transport summary
    transport_summary = f"""
Transport Plan for {place}

Trip Duration: {days} days
Travel Style: {style}
Fixed Budget: {budget if budget and budget > 0 else "Not provided"}
Budget Preference: {budget_preference or "Not specified"}

{transport_strategy}

Style-Based Suggestion:
- {style_tip}

Time-Saving Tips:
- Stay close to the main sightseeing area.
- Group nearby attractions together on the same day.
- Avoid unnecessary back-and-forth travel.
- Book long-distance transport early if prices increase near travel dates.
- Keep some buffer time for delays.

Live Research Used:

{format_results("How to Reach", reach_data)}

{format_results("Local Transport Options", local_data)}

{format_results("Transport Cost Research", cost_data)}
"""

    state["transport_info"] = transport_summary.strip()
    state["warnings"] = warnings

    # ✅ Mark transport agent as completed
    agents = state.get("agents_to_call", [])
    state["agents_to_call"] = [a for a in agents if a != "transport"]

    return state