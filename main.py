"""
Arrivia Agentic Travel Recommendations API
FastAPI application with MCP server integration
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging

from models.recommendation import RecommendationRequest, RecommendationResponse
from models.member import MemberProfile
from models.partner import PartnerConfig
from services.member_service import MemberService
from services.partner_config_service import PartnerConfigService
from services.recommendation_engine import RecommendationEngine

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize services
member_service = MemberService()
partner_service = PartnerConfigService()
recommendation_engine = RecommendationEngine()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events"""
    logger.info("Starting Arrivia Travel Recommendations API")
    yield
    logger.info("Shutting down Arrivia Travel Recommendations API")


# Create FastAPI app
app = FastAPI(
    title="Arrivia Agentic Travel Recommendations API",
    description="AI-powered travel recommendations with partner-specific rule enforcement",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "service": "Arrivia Agentic Travel Recommendations API",
        "version": "1.0.0",
        "status": "operational"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint for monitoring"""
    return {
        "status": "healthy",
        "services": {
            "member_service": "operational",
            "partner_config_service": "operational",
            "recommendation_engine": "operational"
        }
    }


@app.get("/member/{member_id}", response_model=MemberProfile)
async def get_member_profile(member_id: str):
    """
    Get member profile including loyalty tier and travel history
    
    This endpoint is exposed to AI agents via MCP
    """
    logger.info(f"Fetching member profile: {member_id}")
    
    member = await member_service.get_member_profile(member_id)
    
    if not member:
        logger.warning(f"Member not found: {member_id}")
        raise HTTPException(status_code=404, detail=f"Member {member_id} not found")
    
    return member


@app.get("/partner/{partner_id}/config", response_model=PartnerConfig)
async def get_partner_config(partner_id: str):
    """
    Get partner configuration including rules and restrictions
    
    This endpoint is exposed to AI agents via MCP
    """
    logger.info(f"Fetching partner config: {partner_id}")
    
    config = await partner_service.get_partner_config(partner_id)
    
    if not config:
        logger.warning(f"Partner not found: {partner_id}")
        raise HTTPException(status_code=404, detail=f"Partner {partner_id} not found")
    
    return config


@app.post("/recommendations", response_model=RecommendationResponse)
async def get_recommendations(request: RecommendationRequest):
    """
    Get personalized travel recommendations with partner rule enforcement
    
    This is the main endpoint exposed to AI agents via MCP.
    It enforces partner-specific rules including:
    - Recommendation caps
    - Category exclusions
    - Loyalty discount policies
    """
    logger.info(
        f"Generating recommendations for member={request.member_id}, "
        f"partner={request.partner_id}"
    )
    
    # Fetch member profile
    member = await member_service.get_member_profile(request.member_id)
    if not member:
        logger.error(f"Member not found: {request.member_id}")
        raise HTTPException(status_code=404, detail=f"Member {request.member_id} not found")
    
    # Verify member belongs to the partner
    if member.partner_id != request.partner_id:
        logger.error(
            f"Member {request.member_id} does not belong to partner {request.partner_id}"
        )
        raise HTTPException(
            status_code=403,
            detail=f"Member does not belong to partner {request.partner_id}"
        )
    
    # Fetch partner configuration
    partner_config = await partner_service.get_partner_config(request.partner_id)
    if not partner_config:
        logger.error(f"Partner not found: {request.partner_id}")
        raise HTTPException(status_code=404, detail=f"Partner {request.partner_id} not found")
    
    # Generate recommendations with partner rule enforcement
    try:
        recommendations, total_available, rules_applied = await recommendation_engine.get_recommendations(
            member=member,
            partner_config=partner_config
        )
        
        logger.info(
            f"Generated {len(recommendations)} recommendations "
            f"(from {total_available} available) for member {request.member_id}"
        )
        
        return RecommendationResponse(
            member_id=member.member_id,
            partner_id=partner_config.partner_id,
            loyalty_tier=member.loyalty_tier,
            recommendations=recommendations,
            total_available=total_available,
            total_returned=len(recommendations),
            rules_applied=rules_applied
        )
    
    except Exception as e:
        logger.error(f"Error generating recommendations: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Error generating recommendations: {str(e)}"
        )


@app.get("/partners", response_model=list[PartnerConfig])
async def list_partners():
    """List all partner configurations (for testing/debugging)"""
    return await partner_service.list_all_partners()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
