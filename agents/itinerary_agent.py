# from services.llm import call_gemini


# def itinerary_agent(state: dict) -> dict:
#     # ✅ VERY IMPORTANT (for workflow chaining)
#     state["current_agent"] = "itinerary"

#     warnings = state.get("warnings", [])

#     place = state.get("trip_place", "")
#     dates = state.get("trip_dates", "Not specified")
#     days = state.get("trip_days", 3)
#     style = state.get("trip_style", "general")
#     budget = state.get("trip_budget", 0)

#     # ✅ Safety check
#     if not place:
#         state["final_itinerary"] = "Please provide a destination to generate itinerary."
#         return state

#     # ✅ Prompt (improved formatting)
#     prompt = f"""
# You are a professional travel itinerary planner for India.

# Here is all the information gathered:

# DESTINATION: {place}
# DATES: {dates}
# DAYS: {days}
# TRAVEL STYLE: {style}
# BUDGET: INR {budget}

# WEATHER ADVISORY:
# {state.get('weather_info', 'Not available')}

# PLACES & ACTIVITIES:
# {state.get('place_info', 'Not available')}

# TRANSPORT PLAN:
# {state.get('transport_info', 'Not available')}

# BUDGET BREAKDOWN:
# {state.get('budget_info', 'Not available')}

# WARNINGS:
# {', '.join(warnings) if warnings else 'None'}

# ---

# 🎯 TASK:
# Create a clean, structured, and practical **day-wise itinerary**.

# FORMAT STRICTLY:

# Day 1 - [Theme]
# - Morning:
# - Afternoon:
# - Evening:
# - Stay:
# - Estimated Cost:

# Day 2 - [Theme]
# ...

# ✅ Ensure:
# - Activities are realistic for Indian conditions
# - Travel time is optimized
# - Budget is respected
# - Do not overload days

# ---

# ✅ At the end, add:
# Why these choices?
# (Explain key reasoning in 2–3 lines)
# """

#     # ✅ LLM call
#     print("itinerary agent running")
#     itinerary = call_gemini(prompt)

#     # ✅ Store final output
#     state["final_itinerary"] = itinerary

#     agents = state.get("agents_to_call", [])
#     state["agents_to_call"] = [a for a in agents if a != "itinerary"]
#     return state

from services.llm import call_gemini


def itinerary_agent(state: dict) -> dict:
    print("itinerary agent running")

    # ✅ VERY IMPORTANT for workflow chaining
    state["current_agent"] = "itinerary"

    warnings = state.get("warnings", [])

    place = state.get("trip_place", "")
    dates = state.get("trip_dates", "Not specified")
    days = state.get("trip_days", 3)
    style = state.get("trip_style", "general")
    budget = state.get("trip_budget", 0)
    budget_preference = state.get("budget_preference", "")

    # ✅ Safety check
    if not place:
        state["final_itinerary"] = "Please provide a destination to generate itinerary."

        agents = state.get("agents_to_call", [])
        state["agents_to_call"] = [a for a in agents if a != "itinerary"]

        return state

    prompt = f"""
You are a professional travel itinerary planner.

Here is all the information gathered:

DESTINATION:
{place}

DATES:
{dates}

DAYS:
{days}

TRAVEL STYLE:
{style}

FIXED BUDGET:
{budget if budget and budget > 0 else "Not provided"}

BUDGET PREFERENCE:
{budget_preference or "Not specified"}

WEATHER ADVISORY:
{state.get('weather_info', 'Not available')}

PLACES & ACTIVITIES:
{state.get('place_info', 'Not available')}

TRANSPORT PLAN:
{state.get('transport_info', 'Not available')}

BUDGET BREAKDOWN:
{state.get('budget_info', 'Not available')}

WARNINGS:
{', '.join(warnings) if warnings else 'None'}

---

TASK:
Create a clean, structured, realistic, and practical day-wise travel itinerary.

FORMAT STRICTLY:

Day 1 - [Theme]
- Morning:
- Afternoon:
- Evening:
- Stay:
- Estimated Cost:

Day 2 - [Theme]
- Morning:
- Afternoon:
- Evening:
- Stay:
- Estimated Cost:

Continue this format for all {days} days.

---

IMPORTANT RULES:
- Do not overload any day with too many activities.
- Keep travel time practical.
- Use nearby attractions together on the same day.
- Respect the budget preference or provided budget.
- If the user requested minimum feasible budget, keep the itinerary budget-friendly.
- Avoid country-specific assumptions unless the destination clearly requires it.
- Use the budget breakdown provided above while preparing estimated costs.

---

At the end, add this section clearly:

Total Expenses Summary:
- Accommodation Total:
- Food Total:
- Transport Total:
- Activities Total:
- Miscellaneous Total:
- Estimated Grand Total:
- Average Cost Per Day:
- Budget Status:
- Notes / Trade-offs:

If exact expense values are available in the budget breakdown, preserve them.
If values are not exact, provide realistic estimates based on the budget information.

---

Then add:

Why these choices?
Explain the key reasoning in 2–3 lines.

Keep the response clear, practical, and easy to read.
"""

    itinerary = call_gemini(prompt)

    state["final_itinerary"] = itinerary

    # ✅ Mark itinerary agent as completed
    agents = state.get("agents_to_call", [])
    state["agents_to_call"] = [a for a in agents if a != "itinerary"]

    return state