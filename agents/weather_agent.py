# from services.weather_service import get_weather
# from services.llm import call_gemini
# from prompts.weather_prompt import get_weather_prompt


# def weather_agent(state: dict) -> dict:
#     # ✅ VERY IMPORTANT (for dynamic workflow)
#     state["current_agent"] = "weather"

#     place = state.get("trip_place", "")

#     warnings = state.get("warnings", [])

#     # ✅ Handle missing place (safety)
#     if not place:
#         warnings.append("No destination found for weather analysis.")
#         state["weather_info"] = "Weather data not available."
#         state["warnings"] = warnings
#         return state

#     # ✅ Get weather data
#     weather_data = get_weather(place)

#     # ✅ Generate summary using LLM
#     prompt = get_weather_prompt(state, weather_data)
#     print("running weather agent")
#     weather_summary = call_gemini(prompt)

#     # ✅ Error handling
#     if isinstance(weather_data, dict) and weather_data.get("error"):
#         warnings.append(f"Could not fetch live weather for {place}.")

#     # ✅ Save results
#     state["weather_info"] = weather_summary
#     state["warnings"] = warnings

    
#     state["weather_info"] = weather_summary
#     state["warnings"] = warnings

#     # ✅ Mark weather agent as completed
#     agents = state.get("agents_to_call", [])
#     state["agents_to_call"] = [a for a in agents if a != "weather"]


#     return state

from services.weather_service import get_weather
from services.llm import call_gemini
from prompts.weather_prompt import get_weather_prompt


def weather_agent(state: dict) -> dict:
    print("✅ running weather agent")

    # ✅ VERY IMPORTANT (for workflow)
    state["current_agent"] = "weather"

    place = state.get("trip_place", "")
    warnings = state.get("warnings", [])

    # ✅ Debug BEFORE processing
    print("BEFORE weather -> agents:", state.get("agents_to_call"))

    # ✅ Handle missing place
    if not place:
        warnings.append("No destination found for weather analysis.")
        state["weather_info"] = "Weather data not available."
        state["warnings"] = warnings

        return state   # ✅ DON'T remove agent list here

    # ✅ Get weather data
    weather_data = get_weather(place)

    # ✅ Gemini summary
    prompt = get_weather_prompt(state, weather_data)
    weather_summary = call_gemini(prompt)

    # ✅ Handle API failure
    if isinstance(weather_data, dict) and weather_data.get("error"):
        warnings.append(f"Could not fetch live weather for {place}.")

    # ✅ Save results
    state["weather_info"] = weather_summary
    state["warnings"] = warnings

    # ✅ SAFELY remove ONLY "weather"
    state["agents_to_call"] = [
        a for a in state.get("agents_to_call", [])
        if a != "weather"
    ]

    # ✅ Debug AFTER processing
    print("AFTER weather -> agents:", state.get("agents_to_call"))

    return state
