from pydantic import BaseModel
from typing import List, Literal
from datetime import date


class TravelBooking(BaseModel):
    """Represents a past travel booking"""
    destination: str
    booking_date: date
    booking_type: Literal["flight", "hotel", "car", "cruise", "package"]
    

class MemberProfile(BaseModel):
    """Member profile with loyalty and travel history"""
    member_id: str
    loyalty_tier: Literal["Silver", "Gold", "Platinum"]
    travel_history: List[TravelBooking]
    partner_id: str
