"""Read-only adult reference overlay; saved user goals always take priority."""
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

POLICY = "adult-50-20-30-fiber14-v1"
# One example inside adult AMDR ranges, not a required or personalised split.
# Health Canada DRI tables: carbohydrate 45–65%, protein 10–35%, fat 20–35%;
# fibre AI basis 14 g / 1,000 kcal. No body-metric or disease-specific estimation.
REFERENCE_SOURCE = "https://www.canada.ca/en/health-canada/services/food-nutrition/healthy-eating/dietary-reference-intakes/tables/reference-values-macronutrients.html"


def resolve_targets(active):
    goals = {row["nutrient"]: {**row, "source": "user"} for row in active}
    calorie = goals.get("calories")
    if not calorie:
        return list(goals.values())
    try:
        energy = Decimal(str(calorie["target"]))
        if not energy.is_finite() or not 0 < energy <= 10000:
            return list(goals.values())
        amounts = {
            "carbs_g": energy / 8,  # 50% / 4 kcal/g
            "protein_g": energy / 20,  # 20% / 4 kcal/g
            "fat_g": energy / 30,  # 30% / 9 kcal/g
            "fiber_g": energy * Decimal("0.014"),
        }
        rounded = {n: float(v.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)) for n, v in amounts.items()}
    except (InvalidOperation, ValueError, TypeError):
        return list(goals.values())
    # Very small technical calorie values cannot produce meaningful 0.1 g targets.
    if any(v <= 0 for v in rounded.values()):
        return list(goals.values())
    for nutrient, target in rounded.items():
        goals.setdefault(nutrient, {
            "nutrient": nutrient, "target": target, "unit": "g",
            "effective_date": calorie["effective_date"], "source": "calorie_reference",
            "basis_calories": float(energy), "reference_policy": POLICY,
        })
    return list(goals.values())
