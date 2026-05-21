from pydantic import BaseModel
from typing import Literal, Optional


class TravelRecommendation(BaseModel):
    """A single travel recommendation"""
    recommendation_id: str
    destination: str
    category: Literal["flight", "hotel", "car", "cruise", "package"]
    price_range: str
    loyalty_discount: Optional[float] = None
    reason: str  # Why this recommendation
    confidence_score: float  # 0.0 to 1.0


class RecommendationRequest(BaseModel):
    """Request for travel recommendations"""
    member_id: str
    partner_id: str
    max_results: Optional[int] = None


class RecommendationResponse(BaseModel):
    """Response containing filtered recommendations"""
    member_id: str
    partner_id: str
    loyalty_tier: str
    recommendations: list[TravelRecommendation]
    total_available: int  # Before filtering
    total_returned: int  # After partner rules applied
    rules_applied: list[str]  # Which rules were enforced
