# AI Code Comparison

## ❌ What AI Generated (WRONG)

```python
def _apply_partner_rules(self, recommendations, partner_config):
    """AI's version - looks correct but has bugs"""
    filtered = []
    
    for rec in recommendations:
        # Simple string comparison
        if rec.category not in partner_config.excluded_categories:
            filtered.append(rec)
    
    return filtered
```

---

## ✅ What I Built (PRODUCTION-READY)

```python
def _apply_partner_rules(self, recommendations, partner_config):
    """My version - handles edge cases and is debuggable"""
    filtered = []
    rules_applied = []
    
    # Normalize excluded categories for comparison
    excluded = [cat.lower().strip() for cat in partner_config.excluded_categories]
    
    for rec in recommendations:
        # Normalize recommendation category
        rec_category = rec.category.lower().strip() if rec.category else ''
        
        # Check exclusion with normalized values
        if rec_category in excluded:
            # Log every filtered recommendation for debugging
            logger.info(
                f"Filtered out {rec.destination} - "
                f"category '{rec.category}' excluded by partner {partner_config.partner_id}"
            )
            continue
        
        filtered.append(rec)
    
    # Track which rules were applied (audit trail)
    if excluded:
        rules_applied.append(
            f"Excluded categories: {', '.join(partner_config.excluded_categories)}"
        )
    
    return filtered, rules_applied
```

