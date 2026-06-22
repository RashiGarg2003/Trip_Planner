# from services.llm import call_gemini
# from prompts.budget_prompt import get_budget_prompt


# def budget_agent(state: dict) -> dict:
#     # ✅ VERY IMPORTANT (for workflow chaining)
#     state["current_agent"] = "budget"

#     warnings = state.get("warnings", [])

#     days = state.get("trip_days", 1)
#     budget = state.get("trip_budget", 0)

#     # ✅ Safety check
#     if budget == 0:
#         warnings.append("No budget specified. Recommendations may be generic.")

#     # ✅ Generate budget plan
#     prompt = get_budget_prompt(state)
#     print("running budget agent")
#     budget_summary = call_gemini(prompt)

#     # ✅ Budget analysis (smart add)
#     if budget > 0 and days > 0:
#         per_day = budget / days
#         if per_day < 2000:
#             warnings.append(
#                 "Budget seems very tight. Consider increasing or adjusting expectations."
#             )

#     # ✅ Store output
#     state["budget_info"] = budget_summary
#     state["warnings"] = warnings

#     agents = state.get("agents_to_call", [])
#     state["agents_to_call"] = [a for a in agents if a != "budget"]

#     return state

from services.serper_service import search_serper


def budget_agent(state: dict) -> dict:
    print("✅ running budget agent using Serper")

    # ✅ VERY IMPORTANT for workflow chaining
    state["current_agent"] = "budget"

    warnings = state.get("warnings", [])

    place = state.get("trip_place", "")
    days = state.get("trip_days", 3)
    style = state.get("trip_style", "general")
    budget = state.get("trip_budget", 0)
    budget_preference = state.get("budget_preference", "")

    # ✅ Debug BEFORE processing
    print("BEFORE budget -> agents:", state.get("agents_to_call"))

    # ✅ Safety check
    if not place:
        warnings.append("No destination provided for budget planning.")
        state["budget_info"] = "Budget details not available."
        state["warnings"] = warnings

        return state   # ✅ DO NOT modify agents list here

    # ✅ Serper queries
    hotel_query = f"average hotel cost in {place} per night for tourists"
    food_query = f"average food cost per day in {place} for tourists"
    activity_query = f"top tourist activities cost in {place}"

    hotel_data = search_serper(hotel_query, num_results=3)
    food_data = search_serper(food_query, num_results=3)
    activity_data = search_serper(activity_query, num_results=3)

    # ✅ Rule-based estimation
    if budget_preference == "minimum feasible budget" or budget <= 0:
        accommodation_per_day = 1200
        food_per_day = 600
        local_transport_per_day = 400
        activities_per_day = 500
        misc_per_day = 300
        budget_status = "Minimum feasible estimate"
        note = "User requested minimum feasible budget, so estimates use budget-friendly options."

    elif budget < 10000:
        accommodation_per_day = 1000
        food_per_day = 500
        local_transport_per_day = 300
        activities_per_day = 300
        misc_per_day = 200
        budget_status = "Tight"
        note = "Budget is tight, use basic services."

    elif budget < 30000:
        accommodation_per_day = 2500
        food_per_day = 1000
        local_transport_per_day = 800
        activities_per_day = 1000
        misc_per_day = 500
        budget_status = "Moderate"
        note = "Balanced trip possible."

    else:
        accommodation_per_day = 5000
        food_per_day = 1800
        local_transport_per_day = 1500
        activities_per_day = 2000
        misc_per_day = 1000
        budget_status = "Comfortable"
        note = "Comfortable travel possible."

    # ✅ Totals
    accommodation_total = accommodation_per_day * days
    food_total = food_per_day * days
    transport_total = local_transport_per_day * days
    activities_total = activities_per_day * days
    misc_total = misc_per_day * days

    estimated_total = (
        accommodation_total
        + food_total
        + transport_total
        + activities_total
        + misc_total
    )

    per_day = estimated_total / days if days else estimated_total

    # ✅ Warning if budget too low
    if budget > 0 and budget < estimated_total:
        warnings.append(
            "Budget may be lower than realistic travel cost."
        )

    # ✅ Format Serper results safely
    def format_results(title, data):
        if "error" in data:
            return f"{title}: Not available\n"

        results = data.get("organic", [])
        if not results:
            return f"{title}: No data\n"

        text = f"{title}:\n"
        for r in results[:2]:  # keep small
            text += f"- {r.get('title')}\n"
        return text

    live_data = (
        format_results("Hotels", hotel_data)
        + format_results("Food", food_data)
        + format_results("Activities", activity_data)
    )

    # ✅ Final summary
    budget_summary = f"""
Budget Plan for {place}

Duration: {days} days
Style: {style}
Budget Provided: {budget if budget > 0 else "Not provided"}
Preference: {budget_preference or "Not specified"}

Expenses:
- Stay: {accommodation_total}
- Food: {food_total}
- Transport: {transport_total}
- Activities: {activities_total}
- Misc: {misc_total}

Total: {estimated_total}
Per Day: {round(per_day,2)}

Status: {budget_status}

Note:
{note}

Live Research:
{live_data}
"""

    # ✅ Save output
    state["budget_info"] = budget_summary.strip()
    state["warnings"] = warnings

    # ✅ SAFELY remove ONLY "budget"
    state["agents_to_call"] = [
        a for a in state.get("agents_to_call", [])
        if a != "budget"
    ]

    # ✅ Debug AFTER processing
    print("AFTER budget -> agents:", state.get("agents_to_call"))

    return state