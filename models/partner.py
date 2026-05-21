from pydantic import BaseModel
from typing import List, Optional, Union


class PartnerConfig(BaseModel):
    """Partner-specific configuration and rules"""
    partner_id: str
    partner_name: str
    max_recommendations: Optional[int] = None  # None = unlimited
    excluded_categories: List[str] = []  # e.g., ["cruise", "car"]
    loyalty_boost_enabled: bool = True
    
    
class PartnerRule(BaseModel):
    """Individual partner rule"""
    rule_type: str
    rule_value: Union[str, int, bool]
