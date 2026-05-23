import time
import uuid

from django.conf import settings


def _ensure_configured():
    missing = [
        name
        for name, val in {
            "META_ACCESS_TOKEN": settings.META_ACCESS_TOKEN,
            "META_AD_ACCOUNT_ID": settings.META_AD_ACCOUNT_ID,
            "META_PAGE_ID": settings.META_PAGE_ID,
        }.items()
        if not val
    ]
    if missing:
        raise RuntimeError(
            f"Meta credentials missing: {', '.join(missing)}. "
            f"Set them in backend/.env."
        )


def _mock_create() -> dict:
    suffix = uuid.uuid4().hex[:10]
    epoch = int(time.time())
    return {
        "ad_id": f"mock_ad_{epoch}_{suffix}",
        "campaign_id": f"mock_campaign_{epoch}_{suffix}",
        "adset_id": f"mock_adset_{epoch}_{suffix}",
        "creative_id": f"mock_creative_{epoch}_{suffix}",
        "ad_account_id": settings.META_AD_ACCOUNT_ID or "act_000000000",
        "mocked": True,
    }


def create_ad(
    *,
    image_path: str,
    headline: str,
    primary_text: str,
    link_url: str,
    daily_budget_usd: float,
    plan: dict,
    status: str = "ACTIVE",
) -> dict:
    if settings.MOCK_MODE:
        return _mock_create()

    _ensure_configured()

    from facebook_business.adobjects.adaccount import AdAccount
    from facebook_business.api import FacebookAdsApi

    FacebookAdsApi.init(access_token=settings.META_ACCESS_TOKEN)
    account = AdAccount(settings.META_AD_ACCOUNT_ID)

    image = account.create_ad_image(params={"filename": image_path})
    image_hash = image["hash"]

    stub = (headline or "AI Ad")[:40]

    campaign = account.create_campaign(
        params={
            "name": f"AI Campaign - {stub}",
            "objective": plan["campaign_objective"],
            "status": status,
            "special_ad_categories": [],
        }
    )

    adset = account.create_ad_set(
        params={
            "name": f"AI AdSet - {stub}",
            "campaign_id": campaign["id"],
            "daily_budget": int(round(daily_budget_usd * 100)),
            "billing_event": plan["billing_event"],
            "optimization_goal": plan["optimization_goal"],
            "targeting": plan["targeting"],
            "status": status,
        }
    )

    creative = account.create_ad_creative(
        params={
            "name": f"Creative - {stub}",
            "object_story_spec": {
                "page_id": settings.META_PAGE_ID,
                "link_data": {
                    "image_hash": image_hash,
                    "link": link_url,
                    "message": primary_text,
                    "name": headline,
                },
            },
        }
    )

    ad = account.create_ad(
        params={
            "name": f"Ad - {stub}",
            "adset_id": adset["id"],
            "creative": {"creative_id": creative["id"]},
            "status": status,
        }
    )

    return {
        "ad_id": ad["id"],
        "campaign_id": campaign["id"],
        "adset_id": adset["id"],
        "creative_id": creative["id"],
        "ad_account_id": settings.META_AD_ACCOUNT_ID,
    }
