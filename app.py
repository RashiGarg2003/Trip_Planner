import streamlit as st
from graph.workflow import build_graph

st.set_page_config(
    page_title="Smart Trip Planner",
    page_icon="✈️",
    layout="wide"
)

st.title("✈️ Smart Trip Planning Assistant")
st.caption("Powered by Multi-Agent AI | Gemini + LangGraph")

# ✅ Initialize session
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "trip_state" not in st.session_state:
    st.session_state.trip_state = {
        "user_input": "",
        "chat_history": [],

        "trip_place": "",
        "trip_dates": "",
        "trip_days": 0,
        "trip_style": "",
        "trip_budget": 0.0,
        "budget_preference": "",

        "weather_info": "",
        "place_info": "",
        "transport_info": "",
        "budget_info": "",
        "final_itinerary": "",

        "warnings": [],

        "replan_needed": False,
        "change_type": None,

        "need_clarification": False,
        "missing_fields": [],

        "agents_to_call": [],
        "current_agent": ""
    }

# ✅ Sidebar for agent outputs
with st.sidebar:
    st.header("🔍 Agent Outputs")

    selected_agent = st.selectbox(
        "Select Agent Output:",
        [
            "Weather",
            "Destination",
            "Transport",
            "Budget",
            "Final Itinerary"
        ]
    )

    state = st.session_state.trip_state

    if selected_agent == "Weather":
        st.subheader("🌦 Weather Info")
        st.write(state.get("weather_info", "Not available"))

    elif selected_agent == "Destination":
        st.subheader("📍 Destination Info")
        st.write(state.get("place_info", "Not available"))

    elif selected_agent == "Transport":
        st.subheader("🚗 Transport Plan")
        st.write(state.get("transport_info", "Not available"))

    elif selected_agent == "Budget":
        st.subheader("💰 Budget Breakdown")
        st.write(state.get("budget_info", "Not available"))

    elif selected_agent == "Final Itinerary":
        st.subheader("🗺 Final Trip Plan")
        st.write(state.get("final_itinerary", "Not available"))

    if state.get("warnings"):
        st.divider()
        st.subheader("⚠️ Warnings")
        for w in state["warnings"]:
            st.warning(w)

# ✅ Chat messages
for msg in st.session_state.chat_history:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# ✅ Chat input
user_input = st.chat_input("Tell me about your trip...")

if user_input:
    st.session_state.chat_history.append({
        "role": "user",
        "content": user_input
    })

    with st.chat_message("user"):
        st.markdown(user_input)

    with st.chat_message("assistant"):
        with st.spinner("Planning your trip..."):

            current_state = st.session_state.trip_state.copy()

            current_state["user_input"] = user_input

            previous_user_messages = [
                m["content"]
                for m in st.session_state.chat_history[:-1]
                if m["role"] == "user"
            ]

            current_state["chat_history"] = previous_user_messages

            graph = build_graph()
            result = graph.invoke(current_state)

            st.session_state.trip_state = result

            # ✅ Response for chat
            if result.get("need_clarification"):
                missing = result.get("missing_fields", [])
                if missing:
                    response = f"I need more info: {', '.join(missing)}"
                else:
                    response = "I need more details to plan your trip."

            elif result.get("final_itinerary"):
                response = "✅ Your trip plan is ready! Check the sidebar for details."

            else:
                response = "Processing your trip..."

            st.markdown(response)

    st.session_state.chat_history.append({
        "role": "assistant",
        "content": response
    })

# ✅ Main area shows final itinerary ALWAYS
st.divider()
st.subheader("🗺 Final Trip Plan")

if st.session_state.trip_state.get("final_itinerary"):
    st.write(st.session_state.trip_state["final_itinerary"])
else:
    st.info("Your itinerary will appear here after planning.")

# import streamlit as st
# from graph.workflow import build_graph


# st.set_page_config(
#     page_title="Smart Trip Planner",
#     page_icon="✈️",
#     layout="wide"
# )

# st.title("✈️ Smart Trip Planning Assistant")
# st.caption("Powered by Multi-Agent AI | Gemini + LangGraph")


# # ✅ Initialize chat history
# if "chat_history" not in st.session_state:
#     st.session_state.chat_history = []


# # ✅ Initialize trip state
# if "trip_state" not in st.session_state:
#     st.session_state.trip_state = {
#         "user_input": "",
#         "chat_history": [],

#         "trip_place": "",
#         "trip_dates": "",
#         "trip_days": 0,
#         "trip_style": "",
#         "trip_budget": 0.0,

#         "weather_info": "",
#         "place_info": "",
#         "transport_info": "",
#         "budget_info": "",
#         "final_itinerary": "",

#         "warnings": [],

#         # ✅ Replanning fields
#         "replan_needed": False,
#         "change_type": None,

#         # ✅ Clarification fields
#         "need_clarification": False,
#         "missing_fields": [],

#         # ✅ Dynamic agent routing fields
#         "agents_to_call": [],
#         "current_agent": ""
#     }


# # ✅ Display previous messages
# for msg in st.session_state.chat_history:
#     with st.chat_message(msg["role"]):
#         st.markdown(msg["content"])


# # ✅ User input
# user_input = st.chat_input(
#     "Tell me about your trip... (e.g. I want to go to Goa in first week of June)"
# )


# if user_input:
#     # ✅ Add user message to chat
#     st.session_state.chat_history.append({
#         "role": "user",
#         "content": user_input
#     })

#     with st.chat_message("user"):
#         st.markdown(user_input)

#     full_response = ""

#     with st.chat_message("assistant"):
#         with st.spinner("Planning your trip..."):

#             # ✅ Copy existing trip state
#             current_state = st.session_state.trip_state.copy()

#             # ✅ Current user input
#             current_state["user_input"] = user_input

#             # ✅ Previous user messages only
#             # This avoids duplicating current user_input inside planner.py
#             previous_user_messages = [
#                 m["content"]
#                 for m in st.session_state.chat_history[:-1]
#                 if m["role"] == "user"
#             ]

#             current_state["chat_history"] = previous_user_messages

#             # ✅ Build and run graph
#             graph = build_graph()
#             result = graph.invoke(current_state)

#             # ✅ Save updated state
#             st.session_state.trip_state = result

#             response_parts = []

#             # ✅ Show warnings if any
#             if result.get("warnings"):
#                 for warning in result["warnings"]:
#                     response_parts.append(f"⚠️ **Warning:** {warning}")

#             # ✅ FIRST handle clarification
#             # Important: do this before final_itinerary because old itinerary may exist in state
#             if result.get("need_clarification"):
#                 missing = result.get("missing_fields", [])

#                 if missing:
#                     missing_text = ", ".join(missing)
#                     response_parts.append(
#                         f"I need a bit more information. Please provide your {missing_text}."
#                     )
#                 else:
#                     response_parts.append(
#                         "I need a bit more information to plan your trip."
#                     )

#             # ✅ If no clarification needed, show final itinerary
#             elif result.get("final_itinerary"):
#                 response_parts.append(result["final_itinerary"])

#             # ✅ Fallback
#             else:
#                 response_parts.append(
#                     "I could not generate the itinerary yet. Please provide more trip details."
#                 )

#             full_response = "\n\n".join(response_parts)

#             st.markdown(full_response)

#     # ✅ Save assistant response in chat history
#     st.session_state.chat_history.append({
#         "role": "assistant",
#         "content": full_response
#     })