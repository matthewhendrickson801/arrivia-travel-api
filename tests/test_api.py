"""Tests for FastAPI endpoints"""
import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_root_endpoint():
    """Test root endpoint returns service info"""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["service"] == "Arrivia Agentic Travel Recommendations API"
    assert data["status"] == "operational"


def test_health_check():
    """Test health check endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "services" in data


def test_get_member_profile_success():
    """Test fetching existing member profile"""
    response = client.get("/member/member_001")
    assert response.status_code == 200
    data = response.json()
    assert data["member_id"] == "member_001"
    assert data["loyalty_tier"] == "Platinum"
    assert "travel_history" in data


def test_get_member_profile_not_found():
    """Test fetching non-existent member"""
    response = client.get("/member/nonexistent")
    assert response.status_code == 404


def test_get_partner_config_success():
    """Test fetching existing partner config"""
    response = client.get("/partner/partner_bank_a/config")
    assert response.status_code == 200
    data = response.json()
    assert data["partner_id"] == "partner_bank_a"
    assert data["max_recommendations"] == 5
    assert "cruise" in data["excluded_categories"]


def test_get_partner_config_not_found():
    """Test fetching non-existent partner"""
    response = client.get("/partner/nonexistent/config")
    assert response.status_code == 404


def test_get_recommendations_success():
    """Test generating recommendations"""
    response = client.post(
        "/recommendations",
        json={
            "member_id": "member_001",
            "partner_id": "partner_bank_a"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["member_id"] == "member_001"
    assert data["partner_id"] == "partner_bank_a"
    assert "recommendations" in data
    assert "rules_applied" in data


def test_get_recommendations_member_not_found():
    """Test recommendations with invalid member"""
    response = client.post(
        "/recommendations",
        json={
            "member_id": "nonexistent",
            "partner_id": "partner_bank_a"
        }
    )
    assert response.status_code == 404


def test_get_recommendations_partner_mismatch():
    """Test recommendations when member doesn't belong to partner"""
    response = client.post(
        "/recommendations",
        json={
            "member_id": "member_001",
            "partner_id": "partner_credit_union_b"
        }
    )
    assert response.status_code == 403


def test_partner_rule_enforcement_cruise_exclusion():
    """Test that cruise exclusion rule is enforced"""
    response = client.post(
        "/recommendations",
        json={
            "member_id": "member_001",
            "partner_id": "partner_bank_a"
        }
    )
    assert response.status_code == 200
    data = response.json()
    
    # Verify no cruise recommendations
    for rec in data["recommendations"]:
        assert rec["category"] != "cruise"
    
    # Verify rule was applied
    assert any("cruise" in rule.lower() for rule in data["rules_applied"])


def test_partner_rule_enforcement_recommendation_cap():
    """Test that recommendation cap is enforced"""
    response = client.post(
        "/recommendations",
        json={
            "member_id": "member_002",
            "partner_id": "partner_credit_union_b"
        }
    )
    assert response.status_code == 200
    data = response.json()
    
    # Verify cap is enforced (max 3)
    assert len(data["recommendations"]) <= 3
    
    # Verify rule was applied
    assert any("3 recommendations" in rule for rule in data["rules_applied"])


def test_list_partners():
    """Test listing all partners"""
    response = client.get("/partners")
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 3
    assert any(p["partner_id"] == "partner_bank_a" for p in data)
