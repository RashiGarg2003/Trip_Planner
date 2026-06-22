from services.serper_service import search_serper


def destination_agent(state: dict) -> dict:
    print("running destination agent using Serper")

    # ✅ VERY IMPORTANT for workflow chaining
    state["current_agent"] = "destination"

    warnings = state.get("warnings", [])

    place = state.get("trip_place", "")
    dates = state.get("trip_dates", "Not specified")
    style = state.get("trip_style", "general")
    days = state.get("trip_days", 3)

    # ✅ Safety check
    if not place:
        warnings.append("No destination provided for destination planning.")
        state["place_info"] = "Destination details not available."
        state["warnings"] = warnings

        # ✅ Mark destination done
        agents = state.get("agents_to_call", [])
        state["agents_to_call"] = [a for a in agents if a != "destination"]

        return state

    # ✅ Search query for Serper
    query = (
        f"best places to visit in {place} "
        f"for a {style} trip for {days} days in {dates}"
    )

    search_data = search_serper(query, num_results=5)

    # ✅ Handle Serper error
    if "error" in search_data:
        warnings.append("Could not fetch live destination results from Serper.")
        state["place_info"] = (
            f"Live destination research not available for {place}."
        )
        state["warnings"] = warnings

        # ✅ Mark destination done
        agents = state.get("agents_to_call", [])
        state["agents_to_call"] = [a for a in agents if a != "destination"]

        return state

    organic_results = search_data.get("organic", [])

    if not organic_results:
        state["place_info"] = f"No live search results found for {place}."
        state["warnings"] = warnings

        # ✅ Mark destination done
        agents = state.get("agents_to_call", [])
        state["agents_to_call"] = [a for a in agents if a != "destination"]

        return state

    # ✅ Convert search results into readable destination info
    place_summary = f"Live destination research for {place}:\n\n"

    for i, result in enumerate(organic_results[:5], start=1):
        title = result.get("title", "No title")
        snippet = result.get("snippet", "No description available")
        link = result.get("link", "")

        place_summary += f"{i}. {title}\n"
        place_summary += f"   {snippet}\n"

        if link:
            place_summary += f"   Source: {link}\n"

        place_summary += "\n"

    # ✅ Store result in state
    state["place_info"] = place_summary.strip()
    state["warnings"] = warnings

    # ✅ Mark destination agent as completed
    agents = state.get("agents_to_call", [])
    state["agents_to_call"] = [a for a in agents if a != "destination"]

    return state
# from services.llm import call_gemini
# from prompts.destination_prompt import get_destination_prompt


# def destination_agent(state: dict) -> dict:
#     # ✅ VERY IMPORTANT (for workflow chaining)
#     state["current_agent"] = "destination"

#     warnings = state.get("warnings", [])

#     place = state.get("trip_place", "")

#     # ✅ Safety check
#     if not place:
#         warnings.append("No destination provided for place suggestions.")
#         state["place_info"] = "Destination details not available."
#         state["warnings"] = warnings
#         return state

#     # ✅ Generate destination info
#     prompt = get_destination_prompt(state)
#     print("running destination agent")
#     place_summary = call_gemini(prompt)

#     # ✅ Store output
#     state["place_info"] = place_summary
#     state["warnings"] = warnings

#     agents = state.get("agents_to_call", [])
#     state["agents_to_call"] = [a for a in agents if a != "destination"]

#     return state