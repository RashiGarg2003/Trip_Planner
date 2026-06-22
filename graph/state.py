from typing import TypedDict, List, Optional


class TripState(TypedDict, total=False):
    # ✅ User input
    user_input: str
    chat_history: List[str]

    # ✅ Extracted trip details
    trip_place: str
    trip_dates: str
    trip_days: int
    trip_style: str
    trip_budget: float

    # ✅ Agent outputs
    weather_info: str
    place_info: str
    transport_info: str
    budget_info: str
    final_itinerary: str

    # ✅ Orchestration (NEW ✅)
    agents_to_call: List[str]
    current_agent: str

    # ✅ Clarification system (NEW ✅)
    need_clarification: bool
    missing_fields: List[str]

    # ✅ Replanning system (NEW ✅)
    replan_needed: bool
    change_type: Optional[str]

    # ✅ Misc
    warnings: List[str]