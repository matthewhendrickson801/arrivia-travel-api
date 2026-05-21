"""Core recommendation engine with partner rule enforcement"""
import uuid
from typing import List
from models.member import MemberProfile
from models.partner import PartnerConfig
from models.recommendation import TravelRecommendation


class RecommendationEngine:
    """Generates and filters travel recommendations based on partner rules"""
    
    def __init__(self):
        # Mock recommendation pool (in production, this would be a real recommendation algorithm)
        self._base_recommendations = [
            {
                "destination": "Barcelona, Spain",
                "category": "flight",
                "price_range": "$800-$1200",
                "reason": "Popular European destination"
            },
            {
                "destination": "Bali, Indonesia",
                "category": "hotel",
                "price_range": "$150-$300/night",
                "reason": "Trending tropical destination"
            },
            {
                "destination": "Mediterranean Cruise",
                "category": "cruise",
                "price_range": "$2000-$4000",
                "reason": "Luxury cruise experience"
            },
            {
                "destination": "Iceland Road Trip",
                "category": "car",
                "price_range": "$80-$150/day",
                "reason": "Adventure travel trending"
            },
            {
                "destination": "Dubai, UAE",
                "category": "package",
                "price_range": "$1500-$2500",
                "reason": "Luxury package deal"
            },
            {
                "destination": "Costa Rica",
                "category": "hotel",
                "price_range": "$120-$250/night",
                "reason": "Eco-tourism hotspot"
            },
            {
                "destination": "Alaska Cruise",
                "category": "cruise",
                "price_range": "$1800-$3500",
                "reason": "Scenic cruise experience"
            },
            {
                "destination": "Rome, Italy",
                "category": "flight",
                "price_range": "$700-$1100",
                "reason": "Historic European city"
            },
        ]
    
    def _calculate_loyalty_discount(self, tier: str) -> float:
        """Calculate loyalty discount based on tier"""
        discounts = {
            "Silver": 0.05,
            "Gold": 0.10,
            "Platinum": 0.15
        }
        return discounts.get(tier, 0.0)
    
    def _calculate_confidence_score(
        self, 
        recommendation: dict, 
        member: MemberProfile
    ) -> float:
        """Calculate confidence score based on travel history"""
        # Simple scoring: higher if similar to past bookings
        past_categories = [b.booking_type for b in member.travel_history]
        
        if recommendation["category"] in past_categories:
            return 0.85
        elif len(member.travel_history) > 3:
            return 0.70  # Experienced traveler, try new things
        else:
            return 0.60  # New traveler, conservative recommendations
    
    def _generate_base_recommendations(
        self, 
        member: MemberProfile
    ) -> List[TravelRecommendation]:
        """Generate initial recommendations before partner filtering"""
        recommendations = []
        loyalty_discount = self._calculate_loyalty_discount(member.loyalty_tier)
        
        for rec in self._base_recommendations:
            confidence = self._calculate_confidence_score(rec, member)
            
            recommendations.append(
                TravelRecommendation(
                    recommendation_id=str(uuid.uuid4()),
                    destination=rec["destination"],
                    category=rec["category"],
                    price_range=rec["price_range"],
                    loyalty_discount=loyalty_discount if loyalty_discount > 0 else None,
                    reason=rec["reason"],
                    confidence_score=confidence
                )
            )
        
        # Sort by confidence score
        recommendations.sort(key=lambda x: x.confidence_score, reverse=True)
        return recommendations
    
    def _apply_partner_rules(
        self,
        recommendations: List[TravelRecommendation],
        partner_config: PartnerConfig
    ) -> tuple[List[TravelRecommendation], List[str]]:
        """Apply partner-specific rules and return filtered recommendations + rules applied"""
        filtered = recommendations.copy()
        rules_applied = []
        
        # Rule 1: Exclude categories
        if partner_config.excluded_categories:
            original_count = len(filtered)
            filtered = [
                r for r in filtered 
                if r.category not in partner_config.excluded_categories
            ]
            if len(filtered) < original_count:
                excluded = ", ".join(partner_config.excluded_categories)
                rules_applied.append(f"Excluded categories: {excluded}")
        
        # Rule 2: Apply recommendation cap
        if partner_config.max_recommendations is not None:
            if len(filtered) > partner_config.max_recommendations:
                filtered = filtered[:partner_config.max_recommendations]
                rules_applied.append(
                    f"Limited to {partner_config.max_recommendations} recommendations"
                )
        
        # Rule 3: Remove loyalty discount if not enabled
        if not partner_config.loyalty_boost_enabled:
            for rec in filtered:
                rec.loyalty_discount = None
            rules_applied.append("Loyalty discounts disabled by partner")
        
        return filtered, rules_applied
    
    async def get_recommendations(
        self,
        member: MemberProfile,
        partner_config: PartnerConfig
    ) -> tuple[List[TravelRecommendation], int, List[str]]:
        """
        Generate recommendations with partner rule enforcement
        
        Returns:
            - Filtered recommendations
            - Total available before filtering
            - List of rules applied
        """
        # Generate base recommendations
        base_recommendations = self._generate_base_recommendations(member)
        total_available = len(base_recommendations)
        
        # Apply partner-specific rules
        filtered_recommendations, rules_applied = self._apply_partner_rules(
            base_recommendations,
            partner_config
        )
        
        return filtered_recommendations, total_available, rules_applied
