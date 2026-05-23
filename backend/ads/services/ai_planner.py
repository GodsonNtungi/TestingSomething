import json

from django.conf import settings
from openai import OpenAI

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


def plan_ad(
    headline: str,
    primary_text: str,
    target_description: str,
    daily_budget_usd: float,
    link_url: str,
) -> dict:
    if not settings.OPENAI_API_KEY:
        raise RuntimeError("OPENAI_API_KEY is not configured.")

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
