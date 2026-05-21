"""Mock Partner Configuration Service"""
from typing import Optional
from models.partner import PartnerConfig


class PartnerConfigService:
    """Simulates the existing partner configuration service (read-only)"""
    
    def __init__(self):
        # Mock partner configurations
        self._configs = {
            "partner_bank_a": PartnerConfig(
                partner_id="partner_bank_a",
                partner_name="Premium Bank A",
                max_recommendations=5,
                excluded_categories=["cruise"],  # No cruise offers
                loyalty_boost_enabled=True
            ),
            "partner_credit_union_b": PartnerConfig(
                partner_id="partner_credit_union_b",
                partner_name="Community Credit Union B",
                max_recommendations=3,  # Cap at 3 recommendations
                excluded_categories=[],
                loyalty_boost_enabled=True
            ),
            "partner_fintech_c": PartnerConfig(
                partner_id="partner_fintech_c",
                partner_name="Fintech Startup C",
                max_recommendations=None,  # Unlimited
                excluded_categories=["car", "cruise"],  # Flights and hotels only
                loyalty_boost_enabled=False
            ),
        }
    
    async def get_partner_config(self, partner_id: str) -> Optional[PartnerConfig]:
        """Fetch partner configuration by ID (read-only)"""
        return self._configs.get(partner_id)
    
    async def list_all_partners(self) -> list[PartnerConfig]:
        """List all partner configs (for testing)"""
        return list(self._configs.values())
