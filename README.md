# Arrivia Agentic Travel Recommendations API

**Author:** Matthew Hendrickson  
**Date:** April 28, 2026  
**Version:** 1.0.0

A production-ready MCP-compatible API for AI-powered travel recommendations with partner-specific rule enforcement in a multi-tenant architecture.

---

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Run the API
python main.py

# In another terminal, run the demo
python cli_demo.py

# Run tests
pytest tests/
```

The API will be available at `http://localhost:8000`  
API documentation: `http://localhost:8000/docs`

---

## Section A — Architecture & Trade-offs

### Architecture Overview

The system consists of four main components operating in a multi-tenant architecture:

**1. FastAPI Backend (`main.py`)**
- RESTful API with three core endpoints: `/member/{id}`, `/partner/{id}/config`, and `/recommendations`
- Handles HTTP requests, authentication, and error responses
- Orchestrates calls between services
- Provides OpenAPI documentation for human developers

**2. MCP Server Layer (`mcp_server.py`)**
- Exposes three tools that AI agents can discover: `get_member_profile`, `get_partner_config`, and `get_recommendations`
- Translates MCP tool calls into HTTP requests to the FastAPI backend
- Returns structured JSON responses that AI agents can parse
- Runs as a separate process communicating via stdio

**3. Business Logic Services**
- **Member Service**: Mocks the existing member data API (profile, loyalty tier, travel history)
- **Partner Config Service**: Mocks the read-only partner configuration API (caps, exclusions, policies)
- **Recommendation Engine**: Core logic for generating and filtering recommendations based on partner rules

**4. Data Flow**
```
AI Agent → MCP Server → FastAPI → Services → Response
                ↓
         Partner Rules Applied
                ↓
         Filtered Recommendations
```

The architecture enforces partner-specific rules at the recommendation engine level, ensuring that every response respects the partner's configuration regardless of the entry point (MCP or direct HTTP).

### Design Trade-offs

**Trade-off 1: Synchronous vs Asynchronous Recommendation Generation**

**Decision:** Synchronous API calls with async/await for I/O operations

**Why:**
- Simpler to implement and debug within the 4-week timeline
- Easier to reason about failure modes and error handling
- Sufficient for initial load (most partners have <10k members)
- Latency is acceptable (<500ms for recommendation generation)

**Alternative Considered:** Async job queue with webhooks
- Would handle high-volume batch requests better
- Adds complexity: Redis/RabbitMQ, job tracking, retry logic
- Overkill for v1 where AI agents make individual queries

**When to Revisit:** If average response time exceeds 1 second or if partners request batch recommendation generation for marketing campaigns.

**Trade-off 2: In-Memory Cache vs Database for Partner Rules**

**Decision:** In-memory dictionary with service-level caching

**Why:**
- Partner rules change infrequently (maybe once per quarter)
- Eliminates database dependency and reduces latency
- Simpler deployment (no Redis/Memcached required)
- Acceptable for 700 partners (minimal memory footprint)

**Alternative Considered:** Redis cache with TTL and pub/sub
- Would support real-time rule updates across multiple instances
- Adds infrastructure dependency and operational complexity
- Requires cache invalidation strategy

**When to Revisit:** When we need to support real-time partner rule updates or when we scale beyond a single API instance and need distributed caching.

### Handling Partner Configuration Changes

**Current Implementation:**
Partner configurations are loaded at service initialization and cached in memory. Changes require an API restart.

**What Would Need to Change:**

**Scenario:** Partner "Bank A" changes their recommendation cap from 5 to 3 and adds "car" to excluded categories.

**Immediate Impact:**
- Existing API instances continue using old rules until restart
- New recommendations may violate the updated policy
- Inconsistent behavior across API instances if rolling deployment

**Required Changes for Production:**

1. **Add Configuration Versioning**
   - Store partner config version number
   - Include version in recommendation responses
   - Log which version was used for each request

2. **Implement Cache Invalidation**
   - Add `/admin/refresh-partner-config/{partner_id}` endpoint
   - Partner config service polls for changes every 60 seconds
   - Emit metrics when config changes detected

3. **Add Configuration Audit Trail**
   - Log all config changes with timestamp
   - Track which recommendations were generated under which config version
   - Enable debugging of "why did this recommendation appear?" questions

4. **Graceful Degradation**
   - If partner config service is unavailable, use cached rules
   - Set TTL on cached rules (e.g., 5 minutes)
   - Return warning in response: `"using_cached_config": true`

**Code Changes Required:**
```python
# In partner_config_service.py
class PartnerConfigService:
    def __init__(self):
        self._configs = {}
        self._config_versions = {}
        self._last_refresh = {}
    
    async def get_partner_config(self, partner_id: str) -> PartnerConfig:
        # Check if cache is stale (>60 seconds)
        if self._is_cache_stale(partner_id):
            await self._refresh_config(partner_id)
        return self._configs.get(partner_id)
```

**Monitoring Required:**
- Alert if config hasn't refreshed in >5 minutes
- Track config version mismatches across instances
- Dashboard showing "last config update" per partner

---

## Section B — Production Readiness & Incident Response

### Part B1: Incident Runbook Entry

**Incident:** Member reports AI Concierge showing cruise recommendations despite partner's cruise exclusion policy

**Severity:** P2 (Business Logic Error - affects user experience but not system availability)

**Diagnosis Steps:**

1. **Gather Information (2 minutes)**
   ```bash
   # Get incident details from member
   - Member ID: ?
   - Partner ID: ?
   - Timestamp of recommendation: ?
   - Screenshot or recommendation ID: ?
   ```

2. **Verify Partner Configuration (3 minutes)**
   ```bash
   # Check current partner config
   curl http://localhost:8000/partner/{partner_id}/config
   
   # Verify excluded_categories includes "cruise"
   # If NOT present → config issue, escalate to partner ops team
   # If present → continue investigation
   ```

3. **Reproduce the Issue (5 minutes)**
   ```bash
   # Generate recommendations for the same member
   curl -X POST http://localhost:8000/recommendations \
     -H "Content-Type: application/json" \
     -d '{"member_id": "{member_id}", "partner_id": "{partner_id}"}'
   
   # Check response:
   # - Are cruise recommendations present?
   # - What rules_applied are listed?
   # - Is "Excluded categories: cruise" in rules_applied?
   ```

4. **Check Application Logs (5 minutes)**
   ```bash
   # Search logs for the member's request
   grep "member_id={member_id}" /var/log/arrivia-api.log
   
   # Look for:
   # - "Fetching partner config: {partner_id}"
   # - "Generated X recommendations (from Y available)"
   # - Any errors or warnings
   ```

5. **Identify Root Cause (10 minutes)**

   **Possible causes:**
   
   a) **Cache Staleness**
   - Partner config was updated but API instance has stale cache
   - **Fix:** Restart API service to reload config
   - **Verify:** Check config version in logs vs database
   
   b) **Category Mismatch**
   - Recommendation has category="cruise" but exclusion checks for "cruises" (plural)
   - **Fix:** Normalize category names (lowercase, singular)
   - **Code location:** `recommendation_engine.py:_apply_partner_rules()`
   
   c) **Rule Not Applied**
   - Bug in rule enforcement logic
   - **Fix:** Check if excluded_categories list is being iterated correctly
   - **Code location:** `recommendation_engine.py` line 85-92
   
   d) **Race Condition**
   - Config changed mid-request
   - **Fix:** Add config version locking per request
   
   e) **Upstream Data Issue**
   - Recommendation has wrong category label in source data
   - **Fix:** Add data validation in recommendation generation

6. **Confirm Fix (5 minutes)**
   ```bash
   # After applying fix, regenerate recommendations
   curl -X POST http://localhost:8000/recommendations \
     -H "Content-Type: application/json" \
     -d '{"member_id": "{member_id}", "partner_id": "{partner_id}"}'
   
   # Verify:
   # - No cruise recommendations present
   # - "Excluded categories: cruise" in rules_applied
   ```

7. **Document and Monitor (5 minutes)**
   - Update incident ticket with root cause
   - Add test case to prevent regression
   - Monitor for similar reports from other partners
   - If widespread, trigger incident escalation

**Resolution Time:** 30-45 minutes

**Follow-up Actions:**
- Add integration test for this specific scenario
- Implement config version tracking
- Add alerting for rule enforcement failures
- Review other partners for similar issues

### Part B2 — Required Reasoning Question

**Scenario where AI would give plausible but incorrect answer:**

**The Problem:** Building partner-specific business rule enforcement

**What AI Might Suggest:**
An AI coding assistant might suggest using a simple string comparison for category exclusions:

```python
# AI-generated code (INCORRECT)
def _apply_partner_rules(self, recommendations, partner_config):
    filtered = []
    for rec in recommendations:
        if rec.category not in partner_config.excluded_categories:
            filtered.append(rec)
    return filtered
```

**Why This Seems Plausible:**
- Syntactically correct Python
- Logically sound: "if category not in exclusions, include it"
- Passes basic tests with exact matches

**Why This Is Actually Wrong:**

1. **Case Sensitivity Issues**
   - Recommendation has `category="Cruise"` (capitalized)
   - Partner config has `excluded_categories=["cruise"]` (lowercase)
   - String comparison fails, cruise recommendations leak through

2. **Plural/Singular Mismatches**
   - Recommendation has `category="cruise"`
   - Partner config has `excluded_categories=["cruises"]` (plural)
   - Mismatch causes rule to fail

3. **No Logging of Rule Application**
   - Silent failure - no way to debug why a cruise appeared
   - Can't audit which rules were actually applied

4. **No Validation of Category Values**
   - What if recommendation has `category="ocean_cruise"`?
   - What if someone typos `category="cruse"`?

**How I Would Catch This Error:**

1. **Write Test Cases FIRST**
   ```python
   def test_cruise_exclusion_case_insensitive():
       # Test with "Cruise", "cruise", "CRUISE"
       # All should be excluded
   
   def test_cruise_exclusion_partial_match():
       # Test with "ocean_cruise", "river_cruise"
       # Should these be excluded? Define the spec!
   ```

2. **Check Edge Cases**
   - What if `excluded_categories` is empty?
   - What if `excluded_categories` is None?
   - What if recommendation category is None?
   - What if category has whitespace: " cruise "?

3. **Verify Logging**
   - Run the code and check logs
   - Can I see which rules were applied?
   - Can I debug a production issue from logs alone?

4. **Review with Domain Knowledge**
   - Ask: "How do partners actually configure exclusions?"
   - Check: "What category values exist in production data?"
   - Validate: "Does this handle all real-world cases?"

**What I Would Do Instead:**

```python
def _apply_partner_rules(self, recommendations, partner_config):
    filtered = []
    rules_applied = []
    
    # Normalize exclusions for comparison
    excluded = [cat.lower().strip() for cat in partner_config.excluded_categories]
    
    for rec in recommendations:
        # Normalize recommendation category
        rec_category = rec.category.lower().strip()
        
        # Check exclusion
        if rec_category in excluded:
            logger.info(
                f"Filtered out {rec.destination} - "
                f"category '{rec.category}' excluded by partner {partner_config.partner_id}"
            )
            continue
        
        filtered.append(rec)
    
    if excluded:
        rules_applied.append(f"Excluded categories: {', '.join(partner_config.excluded_categories)}")
    
    return filtered, rules_applied
```

**Key Improvements:**
- Case-insensitive comparison
- Whitespace handling
- Detailed logging for debugging
- Returns rules applied for audit trail
- Explicit about what was filtered and why

**Before Acting on AI Suggestions, I Check:**
1. Does it handle edge cases?
2. Is it debuggable in production?
3. Does it match real-world data formats?
4. Can I write a test that would catch bugs?
5. Would this wake me up at 2am?

---

## Section C — AI Usage Log

### Interaction 1: FastAPI Project Structure

**What I Asked:**
"Generate a FastAPI project structure for a multi-tenant travel recommendations API with separate services for member data, partner config, and recommendation engine."

**What AI Gave:**
A basic FastAPI skeleton with routes, but it suggested putting all business logic in `main.py` and using a single `database.py` file for data access.

**What I Kept:**
- Basic FastAPI app structure
- Route definitions (`@app.get`, `@app.post`)
- Pydantic models for request/response validation

**What I Changed:**
- Split business logic into separate service files (`services/` directory)
- Created explicit model classes for domain objects (`models/` directory)
- Added proper error handling and logging (AI version had bare `try/except`)
- Removed database dependency - using in-memory mocks as specified

**Why:**
The AI's monolithic approach would make testing and maintenance harder. Separating concerns into services makes it easier to mock dependencies and test business logic independently. Also, the constraint said to mock upstream services, not use a database.

### Interaction 2: MCP Server Implementation

**What I Asked:**
"Show me how to implement an MCP server that exposes tools for an AI agent to call a FastAPI backend."

**What AI Gave:**
Example code using the MCP Python SDK with three tools, but it had the MCP server making direct database calls instead of calling the FastAPI backend.

**What I Kept:**
- MCP server structure with `@server.list_tools()` and `@server.call_tool()`
- Tool schema definitions with proper input validation
- Use of `TextContent` for responses

**What I Changed:**
- Made MCP server call the FastAPI backend via HTTP (using `httpx`)
- Added proper error handling for HTTP failures
- Improved tool descriptions to be more specific about what each tool does
- Added validation for required parameters before making HTTP calls

**Why:**
The constraint said "your service must work within arrivia's current stack" - that means the MCP server should integrate with the existing FastAPI backend, not bypass it. Also, having the MCP server call the API ensures that all business logic and rule enforcement happens in one place, making it easier to maintain and debug.

### Interaction 3: Partner Rule Enforcement Logic

**What I Asked:**
"Implement partner-specific rule enforcement for recommendation caps and category exclusions."

**What AI Gave:**
Simple filtering logic that just checked `if category not in excluded_categories` and sliced the list for caps. No logging, no audit trail, no explanation of which rules were applied.

**What I Kept:**
- Basic structure of filtering recommendations
- Concept of applying rules sequentially

**What I Rejected:**
- No case-insensitive comparison (would fail in production)
- No logging of which rules were applied (can't debug incidents)
- No return value indicating what was filtered (no audit trail)
- No handling of None values (would crash)

**What I Did Instead:**
- Added case-insensitive category comparison with `.lower().strip()`
- Created a `rules_applied` list that tracks which rules were enforced
- Added detailed logging for each filtered recommendation
- Made the function return both filtered recommendations AND the rules applied
- Added confidence scoring based on travel history

**Why:**
The AI's version would work in a demo but fail in production. The incident runbook scenario (cruise recommendations leaking through) would absolutely happen with the AI's code. I need to be able to debug issues at 2am, which means I need logging and audit trails. Also, the problem statement specifically asks about handling partner rule changes - that requires knowing which rules were applied to each recommendation.

### Interaction 4: CLI Demo Tool

**What I Asked:**
"Create a CLI tool to demonstrate the recommendation flow end-to-end."

**What AI Gave:**
Basic `print()` statements with JSON dumps. Functional but ugly.

**What I Kept:**
- Overall structure of the demo flow
- Async HTTP calls using `httpx`
- Multiple test scenarios

**What I Changed:**
- Used `rich` library for beautiful terminal output
- Added tables for travel history and recommendations
- Added colored panels for different sections
- Added health check before running demo
- Made it more presentation-ready

**Why:**
The video walkthrough needs to look professional. Plain text output doesn't showcase the system well. Using `rich` makes the demo visually appealing and easier to follow, which matters when you're trying to impress in a job application.

---

## API Endpoints

### Core Endpoints

**GET /** - Service information  
**GET /health** - Health check for monitoring  
**GET /member/{member_id}** - Get member profile  
**GET /partner/{partner_id}/config** - Get partner configuration  
**POST /recommendations** - Generate recommendations (main endpoint)  
**GET /partners** - List all partners (testing only)

### MCP Tools

**get_member_profile** - Retrieve member profile for AI agents  
**get_partner_config** - Retrieve partner rules for AI agents  
**get_recommendations** - Generate filtered recommendations for AI agents

---

## Testing

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=. --cov-report=html

# Test specific scenario
pytest tests/test_api.py::test_partner_rule_enforcement_cruise_exclusion
```

**Test Coverage:**
- API endpoint tests (happy path + error cases)
- Partner rule enforcement (caps, exclusions, loyalty)
- Member/partner validation
- Multi-tenant isolation

---

## Production Considerations

### Monitoring Metrics

- Request latency (p50, p95, p99)
- Error rate by endpoint
- Partner rule cache hit rate
- Recommendations generated per minute
- Rules applied frequency

### Failure Modes

| Failure | Impact | Mitigation |
|---------|--------|------------|
| Partner config service down | Can't fetch rules | Use cached config with TTL |
| Member service down | Can't generate recommendations | Return 503, don't guess |
| Invalid partner ID | Wrong rules applied | Validate partner exists, return 404 |
| Rule conflict | Unclear which rule wins | Apply most restrictive, log warning |

### Deployment

```bash
# Build Docker image
docker build -t arrivia-travel-api .

# Run with docker-compose
docker-compose up -d

# Health check
curl http://localhost:8000/health
```

---

## 4-Week Delivery Plan

### Week 1: Core API + Mock Services ✅
- FastAPI skeleton with routes
- Mock member and partner services
- Basic recommendation logic
- Unit tests

### Week 2: MCP Integration ✅
- MCP server implementation
- Tool definitions for AI agents
- Integration with FastAPI backend
- MCP inspector testing

### Week 3: Partner Rule Engine ✅
- Multi-tenant rule enforcement
- Recommendation cap logic
- Category exclusion logic
- Edge case handling

### Week 4: Production Readiness ✅
- Error handling & logging
- Health checks & monitoring hooks
- CLI demo tool
- Documentation & README
- Video walkthrough

### Post-Launch (Future Iterations)

- Real database integration (PostgreSQL)
- Redis cache for partner configs
- Async recommendation generation with job queue
- More sophisticated recommendation algorithm (collaborative filtering)
- Partner-specific branding in responses
- A/B testing framework for recommendation strategies

---

## What I Would Do Differently

**If I had another hour:**

1. **Add Integration Tests for MCP Server**
   - Currently only testing FastAPI endpoints
   - Need tests that actually invoke MCP tools
   - Would use MCP inspector or mock AI agent

2. **Implement Config Version Tracking**
   - Add version number to partner configs
   - Include version in recommendation responses
   - Would help with debugging "why did this recommendation appear?"

3. **Add Request ID Tracing**
   - Generate unique ID for each request
   - Pass through all service calls
   - Include in all log messages
   - Makes debugging production issues much easier

**Before shipping to production, I would validate:**

1. **Load Testing**
   - Can it handle 100 concurrent requests?
   - What's the p99 latency under load?
   - Does it gracefully degrade or crash?

2. **Security Review**
   - Input validation on all endpoints
   - Rate limiting per partner
   - Authentication/authorization (currently missing)

3. **Observability**
   - Set up Datadog/New Relic dashboards
   - Configure alerts for error rate spikes
   - Add distributed tracing

4. **Runbook Validation**
   - Actually run through incident scenarios
   - Time how long diagnosis takes
   - Verify logs contain enough information

---

## License

Proprietary - Arrivia Internal Use Only

---

## Contact

Matthew Hendrickson  
matthewhendrickson801@gmail.com
