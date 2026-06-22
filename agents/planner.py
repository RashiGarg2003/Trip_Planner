# from services.llm import call_gemini
# import json
# import re


# def planner_agent(state: dict) -> dict:
#     user_input = state.get("user_input", "")
#     chat_history = state.get("chat_history", [])

#     # ✅ Create full conversation context
#     full_context = "\n".join(chat_history) + "\n" + user_input

#     # ✅ LLM extraction prompt
#     extract_prompt = f"""
# You are a travel information extractor.

# From the conversation below, extract the following details:
# 1. destination - the place they want to visit. For example, in "plan a trip to Goa", destination is "Goa".
# 2. days - number of days as an integer (default 3 if not mentioned)
# 3. budget - total budget in INR as a number only (default 0 if not mentioned)
# 4. style - travel style: solo / couple / family / friends group / general
# 5. dates - travel dates or month/week mentioned

# Conversation:
# {full_context}

# Reply ONLY in JSON:
# {{
#   "destination": "",
#   "days": 3,
#   "budget": 0,
#   "style": "general",
#   "dates": "Not specified"
# }}
# """

#     raw = call_gemini(extract_prompt)

#     # ✅ Safe JSON parsing
#     try:
#         raw = raw.replace("```json", "").replace("```", "").strip()
#         extracted = json.loads(raw)
#     except:
#         extracted = {
#             "destination": "",
#             "days": 3,
#             "budget": 0,
#             "style": "general",
#             "dates": "Not specified"
#         }

#     # ✅ Extract values with fallback to previous state
#     # ✅ Extract values with fallback to previous state
#     place = extracted.get("destination") or state.get("trip_place", "")
#     days = extracted.get("days") or state.get("trip_days", 3)
#     budget = extracted.get("budget") or state.get("trip_budget", 0)
#     style = extracted.get("style") or state.get("trip_style", "general")
#     dates = extracted.get("dates") or state.get("trip_dates", "Not specified")

# # ✅ Fallback: extract destination from simple sentence like "plan a trip to goa"
#     if not place or place.strip() == "":
#         match = re.search(r"(?:to|for|in)\s+([a-zA-Z\s]+)", user_input, re.IGNORECASE)
#         if match:
#             place = match.group(1).strip()

#     # ✅ -------------------------------
#     # 🔥 STEP 1: Detect Missing Info
#     # ✅ -------------------------------
#     missing_fields = []

# # ✅ Destination missing only if place is actually empty
#     if not place or place.strip() == "":
#         missing_fields.append("destination")

# # ✅ Dates missing if not provided
#     if not dates or str(dates).lower() in ["not specified", "none", "null", ""]:
#         missing_fields.append("dates")

# # ✅ Budget missing if 0 or empty
#     try:
#         if not budget or float(budget) <= 0:
#             missing_fields.append("budget")
#     except:
#         missing_fields.append("budget")

#     need_clarification = len(missing_fields) > 0

#     # ✅ -------------------------------
#     # 🔥 STEP 2: Detect Replanning
#     # ✅ -------------------------------
#     replan = False
#     change_type = None

#     if state.get("trip_place") and place != state["trip_place"]:
#         replan = True
#         change_type = "destination"

#     elif state.get("trip_dates") and dates != state["trip_dates"]:
#         replan = True
#         change_type = "dates"

#     elif state.get("trip_budget") and float(budget) != float(state["trip_budget"]):
#         replan = True
#         change_type = "budget"

#     elif state.get("trip_style") and style != state["trip_style"]:
#         replan = True
#         change_type = "style"

#     # ✅ -------------------------------
#     # 🔥 STEP 3: Orchestration Logic
#     # ✅ -------------------------------
#     agents_to_call = []

#     if need_clarification:
#         # ❌ Do not call any agents yet
#         agents_to_call = []

#     else:
#         # ✅ First time planning → call all agents
#         if not state.get("trip_place"):
#             agents_to_call = ["weather", "destination", "transport", "budget"]

#         # ✅ Replanning logic
#         elif replan:
#             if change_type == "destination":
#                 agents_to_call = ["weather", "destination", "transport"]

#             elif change_type == "dates":
#                 agents_to_call = ["weather"]

#             elif change_type == "budget":
#                 agents_to_call = ["budget"]

#             elif change_type == "style":
#                 agents_to_call = ["destination"]

#         # ✅ General request (no change)
#         else:
#             agents_to_call = ["weather", "destination"]

#     # ✅ -------------------------------
#     # 🔥 STEP 4: Update State
#     # ✅ -------------------------------
#     state.update({
#         "trip_place": place,
#         "trip_days": int(days),
#         "trip_budget": float(budget),
#         "trip_style": style,
#         "trip_dates": dates,

#         "need_clarification": need_clarification,
#         "missing_fields": missing_fields,

#         "replan_needed": replan,
#         "change_type": change_type,

#         "agents_to_call": agents_to_call,
#         "warnings": []
#     })

#     agents = state.get("agents_to_call", [])
#     state["agents_to_call"] = [a for a in agents if a != "planner"]
#     return state


from services.llm import call_gemini
import json
import re


def planner_agent(state: dict) -> dict:
    print("✅ running planner agent")

    user_input = state.get("user_input", "")
    chat_history = state.get("chat_history", [])

    # ✅ Create full conversation context
    full_context = "\n".join(chat_history) + "\n" + user_input

    # ✅ LLM extraction prompt
    extract_prompt = f"""
You are a travel information extractor.

Extract:
- destination
- days
- budget
- style
- dates

Conversation:
{full_context}

Reply ONLY in JSON:
{{
  "destination": "",
  "days": 3,
  "budget": 0,
  "style": "general",
  "dates": "Not specified"
}}
"""

    raw = call_gemini(extract_prompt)

    # ✅ SAFE PARSING (FIXED)
    try:
        raw = raw.replace("```json", "").replace("```", "").strip()
        print("RAW LLM OUTPUT:", raw)

        extracted = json.loads(raw)

        # ✅ Fix: handle if LLM returns list
        if isinstance(extracted, list):
            if len(extracted) > 0:
                extracted = extracted[0]
            else:
                extracted = {}

        # ✅ Ensure dict
        if not isinstance(extracted, dict):
            extracted = {}

    except:
        extracted = {}

    # ✅ Extract values safely
    place = extracted.get("destination") or state.get("trip_place", "")
    days = extracted.get("days") or state.get("trip_days", 3)
    budget = extracted.get("budget") or state.get("trip_budget", 0)
    style = extracted.get("style") or state.get("trip_style", "general")
    dates = extracted.get("dates") or state.get("trip_dates", "Not specified")

    # ✅ Fallback: extract destination from sentence
    if not place or str(place).strip() == "":
        match = re.search(
            r"(?:to|for|in)\s+([a-zA-Z\s]+)",
            user_input,
            re.IGNORECASE
        )
        if match:
            place = match.group(1).strip()

    # ✅ Clean values
    place = str(place).strip()
    style = str(style).strip()
    dates = str(dates).strip()

    try:
        days = int(days)
        if days <= 0:
            days = 3
    except:
        days = 3

    try:
        budget = float(budget)
    except:
        budget = 0.0

    # ✅ -------------------------------
    # 🔥 STEP 1: Missing fields
    # ✅ -------------------------------
    missing_fields = []

    if not place:
        missing_fields.append("destination")

    if not dates or dates.lower() in ["not specified", "none", "null", ""]:
        missing_fields.append("dates")

    try:
        if budget <= 0:
            missing_fields.append("budget")
    except:
        missing_fields.append("budget")

    need_clarification = len(missing_fields) > 0

    # ✅ -------------------------------
    # 🔥 STEP 2: Replanning detection
    # ✅ -------------------------------
    replan = False
    change_type = None

    if state.get("trip_place") and place != state.get("trip_place"):
        replan = True
        change_type = "destination"

    elif state.get("trip_dates") and dates != state.get("trip_dates"):
        replan = True
        change_type = "dates"

    elif state.get("trip_budget") and budget != float(state.get("trip_budget", 0)):
        replan = True
        change_type = "budget"

    elif state.get("trip_style") and style != state.get("trip_style"):
        replan = True
        change_type = "style"

    agents_to_call = []

    if not need_clarification:
        agents_to_call = ["weather", "destination", "transport", "budget"]

    print("✅ Planner setting agents:", agents_to_call)

    # ✅ -------------------------------
    # 🔥 STEP 4: Update state
    # ✅ -------------------------------
    state.update({
        "trip_place": place,
        "trip_days": days,
        "trip_budget": budget,
        "trip_style": style,
        "trip_dates": dates,

        "need_clarification": need_clarification,
        "missing_fields": missing_fields,

        "replan_needed": replan,
        "change_type": change_type,

        "agents_to_call": agents_to_call
    })

    return state
