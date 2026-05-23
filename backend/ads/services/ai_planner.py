import json
import re

from django.conf import settings

SYSTEM_PROMPT = """You are a senior Meta (Facebook + Instagram) ads strategist.
Given an ad's creative content and a free-text description of the desired audience,
choose the optimal Meta Marketing API parameters.

Return ONLY a JSON object with this exact schema:

{
  "campaign_objective": one of
      "OUTCOME_TRAFFIC", "OUTCOME_AWARENESS", "OUTCOME_ENGAGEMENT",
      "OUTCOME_LEADS", "OUTCOME_SALES", "OUTCOME_APP_PROMOTION",
  "optimization_goal": one of
      "LINK_CLICKS", "REACH", "IMPRESSIONS",
      "POST_ENGAGEMENT", "LANDING_PAGE_VIEWS", "OFFSITE_CONVERSIONS",
  "billing_event": "IMPRESSIONS" or "LINK_CLICKS",
  "targeting": {
    "geo_locations": { "countries": ["ISO2 codes, e.g. US, TZ, KE"] },
    "age_min": integer 13-65,
    "age_max": integer 13-65,
    "genders": [1] for male only or [2] for female only, omit field for all,
    "publisher_platforms": subset of ["facebook", "instagram"],
    "facebook_positions": subset of ["feed", "story", "video_feeds", "marketplace"],
    "instagram_positions": subset of ["stream", "story", "explore", "reels"]
  },
  "reasoning": "2-4 sentence explanation of the choices"
}

Rules:
- billing_event must pair sensibly with optimization_goal (LINK_CLICKS pairs with
  LINK_CLICKS, most others pair with IMPRESSIONS).
- Always include publisher_platforms with at least one position per platform.
- If the user's target mentions a country, use ISO2 codes.
- Do NOT include interest IDs; rely on geo + age + placement.
"""

# Best-effort country word → ISO2 for the mock planner so demo output looks alive.
_COUNTRY_HINTS = {
    "tanzania": "TZ", "tz": "TZ", "dar": "TZ", "arusha": "TZ",
    "kenya": "KE", "nairobi": "KE",
    "uganda": "UG", "kampala": "UG",
    "nigeria": "NG", "lagos": "NG",
    "south africa": "ZA", "johannesburg": "ZA", "cape town": "ZA",
    "united states": "US", "usa": "US", "america": "US",
    "united kingdom": "GB", "uk": "GB", "britain": "GB",
    "india": "IN", "germany": "DE", "france": "FR", "canada": "CA",
    "australia": "AU", "brazil": "BR",
}


def _mock_plan(target_description: str, daily_budget_usd: float) -> dict:
    target_lower = target_description.lower()

    countries = sorted({iso for word, iso in _COUNTRY_HINTS.items() if word in target_lower})
    if not countries:
        countries = ["US"]

    age_match = re.search(r"(\d{2})\s*(?:-|to)\s*(\d{2})", target_lower)
    if age_match:
        age_min, age_max = int(age_match.group(1)), int(age_match.group(2))
    else:
        age_min, age_max = 18, 45

    genders = []
    if "women" in target_lower or "female" in target_lower:
        genders = [2]
    elif "men" in target_lower or "male" in target_lower:
        genders = [1]

    targeting = {
        "geo_locations": {"countries": countries},
        "age_min": max(13, min(age_min, 65)),
        "age_max": max(13, min(age_max, 65)),
        "publisher_platforms": ["facebook", "instagram"],
        "facebook_positions": ["feed", "story"],
        "instagram_positions": ["stream", "story", "reels"],
    }
    if genders:
        targeting["genders"] = genders

    return {
        "campaign_objective": "OUTCOME_TRAFFIC",
        "optimization_goal": "LINK_CLICKS",
        "billing_event": "LINK_CLICKS",
        "targeting": targeting,
        "reasoning": (
            f"[MOCK] Demo plan: routing ${daily_budget_usd:.2f}/day to "
            f"link-click traffic across Facebook + Instagram in "
            f"{', '.join(countries)}, ages {targeting['age_min']}-{targeting['age_max']}. "
            f"Set MOCK_MODE=False and add OPENAI_API_KEY for a real AI plan."
        ),
    }


def plan_ad(
    headline: str,
    primary_text: str,
    target_description: str,
    daily_budget_usd: float,
    link_url: str,
) -> dict:
    if settings.MOCK_MODE:
        return _mock_plan(target_description, daily_budget_usd)

    if not settings.OPENAI_API_KEY:
        raise RuntimeError("OPENAI_API_KEY is not configured.")

    from openai import OpenAI

    client = OpenAI(api_key=settings.OPENAI_API_KEY)
    user_msg = (
        f"Ad headline: {headline}\n"
        f"Ad body: {primary_text}\n"
        f"Destination URL: {link_url}\n"
        f"Daily budget: ${daily_budget_usd:.2f} USD\n\n"
        f"Audience target (free text): {target_description}\n\n"
        f"Pick the optimal Meta settings."
    )
    response = client.chat.completions.create(
        model=settings.OPENAI_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_msg},
        ],
        response_format={"type": "json_object"},
        temperature=0.4,
    )
    return json.loads(response.choices[0].message.content)
