"""Mock Member Data Service"""
from datetime import date, timedelta
from typing import Optional
from models.member import MemberProfile, TravelBooking


class MemberService:
    """Simulates the existing member data service"""
    
    def __init__(self):
        # Mock data for demonstration
        self._members = {
            "member_001": MemberProfile(
                member_id="member_001",
                loyalty_tier="Platinum",
                partner_id="partner_bank_a",
                travel_history=[
                    TravelBooking(
                        destination="Paris, France",
                        booking_date=date.today() - timedelta(days=90),
                        booking_type="flight"
                    ),
                    TravelBooking(
                        destination="Tokyo, Japan",
                        booking_date=date.today() - timedelta(days=60),
                        booking_type="hotel"
                    ),
                    TravelBooking(
                        destination="Caribbean Cruise",
                        booking_date=date.today() - timedelta(days=30),
                        booking_type="cruise"
                    ),
                ]
            ),
            "member_002": MemberProfile(
                member_id="member_002",
                loyalty_tier="Gold",
                partner_id="partner_credit_union_b",
                travel_history=[
                    TravelBooking(
                        destination="New York, NY",
                        booking_date=date.today() - timedelta(days=120),
                        booking_type="flight"
                    ),
                    TravelBooking(
                        destination="Los Angeles, CA",
                        booking_date=date.today() - timedelta(days=45),
                        booking_type="car"
                    ),
                ]
            ),
            "member_003": MemberProfile(
                member_id="member_003",
                loyalty_tier="Silver",
                partner_id="partner_bank_a",
                travel_history=[
                    TravelBooking(
                        destination="Miami, FL",
                        booking_date=date.today() - timedelta(days=180),
                        booking_type="hotel"
                    ),
                ]
            ),
        }
    
    async def get_member_profile(self, member_id: str) -> Optional[MemberProfile]:
        """Fetch member profile by ID"""
        return self._members.get(member_id)
    
    async def get_member_by_partner(self, partner_id: str) -> list[MemberProfile]:
        """Get all members for a partner (for testing)"""
        return [m for m in self._members.values() if m.partner_id == partner_id]
