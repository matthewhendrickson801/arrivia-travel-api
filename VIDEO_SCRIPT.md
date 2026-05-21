# Video Walkthrough Script (6-8 minutes)

## Setup Before Recording
- Have API running: `python main.py`
- Have browser open to: `http://localhost:8000/docs`
- Have code editor open with files in tabs:
  - Tab 1: `mcp_server.py`
  - Tab 2: `services/recommendation_engine.py`
  - Tab 3: `AI_COMPARISON.md`
- Have terminal ready for live demo

---

## Part 1: API Overview (60 seconds)

**[Show browser with API docs at http://localhost:8000/docs]**

"Hi, I'm Matthew Hendrickson. I built an Agentic Travel Recommendations API for arrivia.

**THE PROBLEM:**
Arrivia serves 700+ financial partners, and each has different business rules. Bank A caps recommendations at 3. Credit Union B excludes cruises. Insurance Company C disables loyalty discounts. We need an API that AI agents can call to generate personalized recommendations while enforcing these partner-specific rules.

**[Scroll through the API endpoints]**

Here's what I built - a FastAPI backend with six endpoints. The main one is POST /recommendations, which takes a member ID and partner ID and returns filtered recommendations.

**MY ARCHITECTURE:**
Three layers: FastAPI backend handles HTTP traffic. MCP server exposes tools for AI agents. Recommendation engine enforces partner rules. The key: rule enforcement happens in one place, so we have a single source of truth.

Let me show you the code."

---

## Part 2: Code Walkthrough (3 minutes)

### MCP Server (60 seconds)

**[Switch to mcp_server.py, scroll to @server.list_tools()]**

"This is the MCP server - how AI agents interact with the API.

I defined three tools: get_member_profile, get_partner_config, and get_recommendations. Each has a description and schema so AI agents know what parameters to send.

**[Scroll to @server.call_tool()]**

When an AI agent invokes a tool, this function handles it. We validate the parameters, make an HTTP call to the FastAPI backend, and return the response. 

The key design: the MCP server is just a translation layer. No business logic here. Everything happens in the backend, so we have one place to maintain."

### Rule Enforcement (90 seconds)

**[Switch to recommendation_engine.py, scroll to _apply_partner_rules around line 117]**

"Here's the core logic - partner rule enforcement.

This function takes recommendations and partner config, then applies three rules:

**[Point to line 127]**

Rule 1: Category exclusions. If a partner excludes cruises, filter them out. I'm using .lower() and .strip() for case-insensitive comparison because production data isn't always clean.

**[Point to line 135]**

Rule 2: Recommendation caps. If a partner limits to 3, we keep the top 3 by confidence score.

**[Point to line 143]**

Rule 3: Loyalty discounts. Some partners disable these, so we remove them.

**[Point to rules_applied list]**

Critically, we track which rules were applied. This creates an audit trail - every response shows exactly what was filtered and why. This makes debugging production issues much easier."

---

## Part 3: Live Demo (90 seconds)

**[Switch to terminal, run: python3 cli_demo.py]**

"Let me show this working. This CLI demo simulates what an AI agent would do.

**[Point to Scenario 1 as it runs]**

Scenario 1: Platinum member who's booked cruises before. But her partner - Bank A - excludes cruises.

Watch: We get 5 recommendations, zero cruises. Even though she loves cruises, the partner rule was enforced.

Rules applied shows: 'Excluded categories: cruise' and 'Limited to 5 recommendations.'

**[Point to Scenario 2]**

Scenario 2: Gold member with Credit Union B, which caps at 3 recommendations.

We generated 8 total, but only returned 3 - the highest confidence ones.

This demonstrates multi-tenant rule enforcement. Different partners, different rules, same code."

---

## Part 4: AI Question (2 minutes)

**[Switch to AI_COMPARISON.md]**

"Now the AI question: where did I disagree with AI-generated code?

**[Show top code block]**

When implementing category exclusions, I asked an AI assistant for filtering logic. It gave me this - simple string comparison. Looks correct, would pass basic tests.

But it has a critical bug: case sensitivity. If a recommendation has 'Cruise' with capital C and the config has 'cruise' lowercase, the comparison fails. The cruise slips through.

This is the exact bug in the incident runbook - members seeing cruise recommendations when they shouldn't.

**[Scroll to your version]**

Here's what I built instead. Key differences:

.lower() for case-insensitive comparison. .strip() for whitespace handling. Logging for every filtered recommendation. And rules_applied list for audit trail.

**HOW I CAUGHT IT:**

I wrote tests first. Test with 'Cruise', 'cruise', 'CRUISE' - all should be filtered. The AI's code failed these tests.

I also thought about production: data is messy, systems fail at 2am, you need to be able to debug from logs alone.

**THE LESSON:**

AI is great for boilerplate, but it doesn't think about edge cases, production failure modes, or debuggability. My process: use AI to get started, then ask 'what are the edge cases?' and 'can I debug this at 2am?'

The AI's version works in a demo. My version works in production.

That's the difference between code that works and code that's production-ready."

---

## Part 5: Wrap Up (30 seconds)

**[Can show README or just talk]**

"If I had more time, I'd add: integration tests for the MCP server, request ID tracing for debugging, and config version tracking.

Before production: load testing, security review with authentication, and observability dashboards.

This demonstrates I can build end-to-end systems, think about production failure modes, and use AI tools effectively while maintaining critical judgment.

Thanks for watching."

---

## Total Time: ~6-7 minutes

**Breakdown:**
- Part 1 (API): 60 sec
- Part 2 (Code): 3 min
- Part 3 (Demo): 90 sec
- Part 4 (AI): 2 min
- Part 5 (Wrap): 30 sec

---

## Recording Tips

- **Keep it high-level** - don't dive into technical details
- **Point and explain** - show code, explain what it does, move on
- **Let the demo run** - don't over-explain, the output speaks for itself
- **Stay on script** - if you start going down a rabbit hole, stop and move to next section
- **Practice once** - time yourself to make sure you're 6-8 minutes

---

Good luck! 🚀

---

## Part 2: Code Walkthrough (5 minutes)

### 2A: MCP Server Design (2 minutes)

**[Show mcp_server.py in code editor]**

"Let me start with the MCP server - this is what makes the system 'agentic.' MCP stands for Model Context Protocol, which is a standard way for AI agents to discover and invoke tools.

**[Scroll to @server.list_tools() section]**

Here I've defined three tools that AI agents can discover:

Tool 1: get_member_profile - this retrieves a member's profile including their loyalty tier, travel preferences, and booking history. The AI agent needs this to understand who they're making recommendations for.

Tool 2: get_partner_config - this fetches the partner's business rules. Things like: what's the maximum number of recommendations? Are there any excluded categories like cruises or car rentals? Do they allow loyalty discounts?

Tool 3: get_recommendations - this is the main tool. It takes a member ID and partner ID, and returns personalized recommendations that respect the partner's rules.

Each tool has a detailed description and a JSON schema that defines the required parameters. This is important because AI agents need to know exactly what to send. For example, get_recommendations requires both member_id and partner_id as strings.

**[Scroll to @server.call_tool() function]**

Now when an AI agent actually invokes one of these tools, this function handles the request.

Let me walk through what happens: First, we extract the tool name and arguments from the request. Then we validate that we have the required parameters - if the AI agent forgot to include member_id, we return a clear error message.

Next, we construct the appropriate HTTP request to our FastAPI backend. For example, if the tool is get_recommendations, we make a POST request to the /recommendations endpoint with the member_id and partner_id in the body.

We're using httpx here, which is an async HTTP client. This is important because we don't want to block while waiting for the API response.

**[Point to error handling]**

Notice the error handling: if the HTTP request fails, we catch the exception and return a structured error message to the AI agent. We're not just letting it crash - we're giving the AI agent enough information to understand what went wrong and potentially retry or take a different action.

Finally, we return the response as TextContent, which is the MCP format for tool responses.

**THE KEY DESIGN DECISION HERE:**
The MCP server doesn't contain any business logic. It's purely a translation layer. It takes MCP tool calls and converts them to HTTP requests. All the actual recommendation logic, all the rule enforcement, all the data validation - that happens in the FastAPI backend.

Why does this matter? Because it means we can change the business logic without touching the MCP server. And if we want to add a fourth tool later, we just add it here and point it to a new endpoint. The architecture is extensible.

This also means if someone wants to call our API directly via HTTP instead of through an AI agent, they get the exact same behavior. Same rules, same validation, same responses. Single source of truth."

### 2B: Partner Rule Enforcement (2 minutes)

**[Show services/recommendation_engine.py in code editor, scroll to _apply_partner_rules function]**

"Now let me show you the core business logic - this is where partner rules are actually enforced.

This function takes two inputs: a list of recommendations that we generated based on the member's profile, and the partner's configuration that defines their business rules.

Let me walk through the three types of rules we enforce:

**[Point to category exclusion logic]**

Rule 1: Category exclusions.

If a partner has excluded certain categories - let's say they've excluded 'cruise' - we need to filter out all cruise recommendations.

Now here's where production thinking comes in. I'm not just doing a simple string comparison. I'm using .lower() and .strip() to normalize both the recommendation category and the excluded categories.

Why? Because in real production systems, data isn't always clean. Maybe the recommendation has 'Cruise' with a capital C. Maybe there's trailing whitespace like 'cruise '. If I just did a direct string comparison, those would slip through, and we'd have the exact bug described in the incident runbook - members seeing cruise recommendations when they shouldn't.

**[Point to logging statement]**

And notice: every time we filter out a recommendation, we log it. We log which destination was filtered, which category it was, and which partner's rule caused it to be filtered.

This is critical for debugging. When someone reports a bug at 2am, I need to be able to grep the logs and see exactly what happened. Did we filter out cruises? Yes, here's the log line. Did we miss one? Then I can see which recommendation slipped through and why.

**[Scroll to recommendation cap logic]**

Rule 2: Recommendation caps.

Some partners want to limit the number of recommendations. Maybe they only want to show 3 offers to avoid overwhelming their members.

The recommendations are already sorted by confidence score - members who've booked beach resorts in the past get beach resort recommendations ranked higher. So when we apply the cap, we're keeping the best N recommendations and discarding the rest.

**[Point to rules_applied list]**

And again, we track this. We add 'Limited to 3 recommendations' to the rules_applied list so it shows up in the response.

**[Scroll to loyalty discount logic]**

Rule 3: Loyalty discount policies.

Some partners disable loyalty discounts because they handle rewards through their own systems. If that's the case, we remove the loyalty_discount field from each recommendation.

This is a subtle rule, but it matters. If we returned a loyalty discount that the partner doesn't actually honor, members would be confused and frustrated.

**[Scroll to the return statement]**

Finally, we return two things: the filtered recommendations, and the list of rules that were applied.

This rules_applied list is what makes the system debuggable. Every response includes a human-readable explanation of which rules were enforced. 'Excluded categories: cruise.' 'Limited to 5 recommendations.' 'Loyalty discounts disabled.'

If there's ever a question about why a particular recommendation appeared or didn't appear, we can look at this field and know exactly what happened."

### 2C: Design Decision I'm Most Proud Of (1 minute)

**[Show models/recommendation.py - RecommendationResponse class]**

"The design decision I'm most proud of is this RecommendationResponse model.

Most APIs would just return a list of recommendations. But I'm returning additional metadata that makes the system observable and debuggable.

**[Point to each field]**

member_id and partner_id: so we know who this response was for.

recommendations: the actual list of offers.

total_available: how many recommendations we generated before applying partner rules. Maybe we generated 8 recommendations based on the member's travel history.

total_returned: how many we're actually returning after partner rules. Maybe the partner caps at 3, so we only return 3.

rules_applied: the list of which specific rules were enforced.

Why does this matter?

Imagine you're on call at 2am. A partner calls and says 'Our member is complaining they're only seeing 3 recommendations when they used to see more.'

With this response structure, you can look at a single API response and immediately understand what happened. total_available is 8, total_returned is 3, rules_applied says 'Limited to 3 recommendations per partner policy.'

You can tell the partner: 'Your configuration caps recommendations at 3. If you want to show more, we need to update your partner config.'

No digging through logs. No reproducing the issue. No guessing. The response itself tells you everything you need to know.

This is production thinking. It's not just about making the code work - it's about making it debuggable when something goes wrong. And in production, something always goes wrong eventually."

---

## Part 3: Live Demo (2 minutes)

**[Switch to terminal, make sure API is running in background]**

"Now let me show you this working end-to-end. I built a CLI demo tool that simulates what an AI agent would do.

**[Run: python cli_demo.py]**

This demo runs through two scenarios that demonstrate multi-tenant rule enforcement.

**SCENARIO 1: Platinum Member with Cruise Exclusion**

**[Point to the member profile section as it displays]**

First, we fetch the member profile. This is Sarah Chen, member ID M001. She's a Platinum tier member, which is important because that affects her confidence scores.

Look at her travel history - she's booked cruises before. Caribbean cruise in 2024, Mediterranean cruise in 2025. So based on her history, our recommendation algorithm would naturally want to suggest more cruise packages.

**[Point to partner config section]**

Now we fetch the partner config. This is Bank A, partner ID P001. Look at their rules:
- Maximum 5 recommendations
- Excluded categories: cruise
- Loyalty discounts: enabled

So even though this member loves cruises, Bank A has a policy against offering cruise packages. Maybe they had a bad experience with a cruise vendor, maybe they have compliance reasons - doesn't matter. The rule is: no cruises.

**[Point to recommendations section as it displays]**

Now watch what happens when we generate recommendations.

We get 5 recommendations back - all beach resorts, adventure packages, city tours. Notice: zero cruise recommendations, even though this member has a strong cruise booking history.

**[Point to the rules applied section]**

And look at the bottom: 'Rules Applied' shows us exactly what happened:
- 'Excluded categories: cruise' - we filtered out cruise recommendations
- 'Limited to 5 recommendations' - we capped at the partner's maximum

The system is working correctly. It respected the partner's business rules even though it meant not showing this member her preferred travel category.

**[Let Scenario 2 run]**

**SCENARIO 2: Gold Member with Strict Cap**

Now scenario 2. This is John Smith, a Gold tier member. His partner is Credit Union B, which has even stricter rules - they cap at 3 recommendations.

**[Point to recommendations]**

We generated recommendations based on his travel history, but we only returned 3 - the highest confidence ones. The rules_applied field shows 'Limited to 3 recommendations per partner policy.'

**[Point to total_available vs total_returned if visible in output]**

If you look at the response metadata, total_available might be 8 or 10, but total_returned is 3. We're being transparent about the fact that we're filtering.

**WHY THIS MATTERS:**

This demonstrates that the system correctly enforces different rules for different partners. Bank A gets 5 recommendations with cruise exclusions. Credit Union B gets 3 recommendations with no exclusions. Same code, same API, different rules based on partner configuration.

This is true multi-tenancy. Each partner gets their own isolated rule set, and we enforce it consistently every time."

---

## Part 4: What Would You Do Differently? (2 minutes)

**[Back to code editor or show README]**

"Now let me talk about what I would do differently if I had more time, and what I would validate before shipping this to production.

**IF I HAD ANOTHER HOUR:**

First thing: Integration tests for the MCP server.

Right now I have comprehensive tests for the FastAPI endpoints - I'm testing that the recommendation engine correctly applies rules, that error handling works, that validation catches bad inputs. But I'm not testing the actual MCP tool invocations.

What I would do: Use the MCP inspector tool to verify that an AI agent can actually discover these three tools, that the tool schemas are correct, and that invoking the tools returns the expected responses. This would catch issues like: did I define the input schema correctly? Is the tool description clear enough for an AI agent to understand when to use it?

Second thing: Request ID tracing.

In a distributed system, you need to be able to trace a single request through all the services it touches. What I would add: generate a unique request ID at the API gateway level, pass it through every service call, and include it in every log message.

Why this matters: Imagine you're debugging an issue where a member got the wrong recommendations. With request ID tracing, you grep the logs for that one ID and you see the entire flow: 'Request abc123: fetched member profile, fetched partner config, generated 8 recommendations, applied cruise exclusion, returned 5 recommendations.' Without it, you're trying to correlate timestamps across different log files, which is painful.

Third thing: Configuration version tracking.

Right now if a partner changes their rules - let's say they go from 5 recommendations to 3 - we don't track which version of the config was used for each recommendation.

What I would add: A version number on partner configs. Every time a partner updates their rules, increment the version. Include that version number in the recommendation response. Store it in an audit log.

Why this matters: A partner calls and says 'Why did this member get 5 recommendations yesterday but only 3 today?' With version tracking, you can say 'Yesterday we used config version 2 which allowed 5. Today we're using version 3 which caps at 3. The change was made at 2pm yesterday.'

**BEFORE SHIPPING TO PRODUCTION:**

Load testing is critical.

I need to know: Can this system handle 100 concurrent requests? What about 1000? What's the p50 latency? What's the p99? At what point does it start to degrade?

I would use a tool like Locust or k6 to simulate realistic traffic patterns. Not just steady load - also spike traffic, because that's what happens during peak booking seasons.

Security review is non-negotiable.

Right now there's no authentication on these endpoints. Anyone who can reach the API can call it. In production, we need API keys at minimum, probably OAuth for partner-specific access.

I would also add rate limiting per partner. If a partner's AI agent goes haywire and starts making 10,000 requests per second, we need to throttle them without affecting other partners.

Input validation needs to be bulletproof. What if someone sends a member_id that's a SQL injection attempt? What if they send a partner_id that's 10 megabytes of garbage? We need to validate and sanitize all inputs.

Observability is how you know if the system is healthy.

I would set up Datadog or New Relic dashboards showing:
- Request rate and latency by endpoint
- Error rate by error type
- Partner rule cache hit rate
- Which rules are being applied most frequently

And I would configure alerts: If error rate exceeds 1%, page someone. If p99 latency exceeds 2 seconds, send a warning. If the partner config service is unreachable, that's a critical alert.

Finally, I would actually run through the incident runbook scenarios.

I wrote a runbook for the cruise exclusion bug. But have I actually tested it? Can I really diagnose that issue in 30 minutes using just the logs and the response metadata?

I would simulate the incident: Manually create a scenario where a cruise recommendation slips through. Then follow the runbook step by step and see if it actually leads me to the root cause. If it doesn't, update the runbook or add more logging.

The goal is: When something breaks at 2am, the person on call should be able to follow the runbook and fix it without needing to wake up the person who wrote the code."

---

## Part 5: Mandatory AI Question (2 minutes)

**[Show services/recommendation_engine.py or README Section C]**

"Now the mandatory AI question: Describe a specific moment where you disagreed with what the AI gave you and explain what you did differently.

The biggest moment was when I was implementing the partner rule enforcement logic - specifically the category exclusion feature.

**THE SETUP:**

I needed to filter out recommendations based on excluded categories. For example, if a partner excludes 'cruise', we shouldn't show any cruise recommendations to their members.

I asked an AI coding assistant: 'Implement filtering logic to exclude recommendations based on partner config excluded categories.'

**WHAT THE AI GAVE ME:**

The AI generated code that looked like this:

```python
def _apply_partner_rules(self, recommendations, partner_config):
    filtered = []
    for rec in recommendations:
        if rec.category not in partner_config.excluded_categories:
            filtered.append(rec)
    return filtered
```

**WHY IT SEEMED PLAUSIBLE:**

This code is syntactically correct Python. The logic is sound: 'if the recommendation's category is not in the list of excluded categories, include it.' It would pass basic unit tests where everything matches exactly.

If I had just copied and pasted this code and moved on, it would have worked in my demo. The tests would pass. It would look fine.

**WHY IT'S ACTUALLY WRONG:**

But this code has a critical production bug that would absolutely happen in the real world.

The problem is case sensitivity and data normalization.

Imagine this scenario: A recommendation comes in with category='Cruise' - capital C. The partner config has excluded_categories=['cruise'] - lowercase c. The string comparison 'Cruise' not in ['cruise'] evaluates to True, so the cruise recommendation gets included even though it should be excluded.

Or imagine: The recommendation has category='cruise ' with trailing whitespace. Again, 'cruise ' not in ['cruise'] is True, so it slips through.

This is exactly the incident described in the runbook: A member reports seeing cruise recommendations when their partner has cruise exclusions enabled. This bug would cause that incident.

**HOW I CAUGHT THIS:**

I caught it by writing test cases before accepting the AI's code.

I wrote tests like:
- test_cruise_exclusion_case_insensitive: Test with 'Cruise', 'cruise', 'CRUISE'
- test_cruise_exclusion_with_whitespace: Test with 'cruise ', ' cruise', ' cruise '
- test_cruise_exclusion_with_none: What if category is None?

When I ran these tests against the AI's code, they failed. The case-insensitive test failed immediately.

I also thought about the real world: In production systems, data is messy. Different services might use different casing conventions. There might be typos, whitespace, encoding issues. You can't assume perfect data.

**WHAT I DID INSTEAD:**

I rewrote the function to handle these edge cases:

```python
def _apply_partner_rules(self, recommendations, partner_config):
    filtered = []
    rules_applied = []
    
    # Normalize excluded categories for comparison
    excluded = [cat.lower().strip() for cat in partner_config.excluded_categories]
    
    for rec in recommendations:
        # Normalize recommendation category
        rec_category = rec.category.lower().strip() if rec.category else ''
        
        # Check exclusion with normalized values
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

**KEY IMPROVEMENTS:**

First: Case-insensitive comparison using .lower(). Now 'Cruise' and 'cruise' are treated the same.

Second: Whitespace handling using .strip(). Now 'cruise ' and 'cruise' are treated the same.

Third: None handling. If category is None, we convert it to an empty string instead of crashing.

Fourth: Detailed logging. Every time we filter out a recommendation, we log which destination, which category, and which partner's rule caused it. This is critical for debugging the incident in the runbook.

Fifth: Audit trail. We return not just the filtered recommendations, but also a list of which rules were applied. This goes into the API response so we can see exactly what happened.

**THE LESSON:**

AI is excellent for generating boilerplate code and getting you 80% of the way there. But that last 20% - handling edge cases, thinking about production failure modes, making the code debuggable - that requires human judgment.

The AI doesn't know that your production data has inconsistent casing. It doesn't know that you'll be debugging this at 2am when something breaks. It doesn't think about observability and audit trails.

My process is: Use AI to generate the initial code, but then ask: What are the edge cases? What could go wrong in production? How would I debug this if it breaks? What does the incident runbook need?

Write tests that cover those edge cases. Run the code. Break it intentionally. See what the error messages look like. Check if the logs have enough information.

Don't trust AI output blindly. Validate it. Test it. Think about how it fails.

The AI's version would work in a demo. My version works in production when you're on call at 2am and a partner is calling because their members are seeing cruise recommendations they shouldn't see.

That's the difference between code that works and code that's production-ready.

Thank you for watching."

---

## Recording Tips

1. **Keep energy up** - you're excited about this project
2. **Show, don't just tell** - run the code, show the output
3. **Point to specific lines** - use cursor to highlight what you're talking about
4. **Time yourself** - practice to hit 8-10 minutes
5. **Have water nearby** - 10 minutes of talking is long
6. **Test audio/video** - make sure screen is readable

## What to Have Visible

- Terminal with API running
- Browser with API docs (http://localhost:8000/docs)
- Code editor with key files open
- CLI demo ready to run
- README for reference

## Backup Plan

If live demo fails:
- Have screenshots ready
- Have pre-recorded demo as backup
- Can show API docs instead of running code

---

Good luck! You got this. 🚀
