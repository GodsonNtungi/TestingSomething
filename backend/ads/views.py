import os
import uuid

from django.conf import settings
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from .services import ai_planner, meta_client

ALLOWED_EXTS = {"png", "jpg", "jpeg", "gif", "webp"}


class HealthView(APIView):
    def get(self, request):
        return Response(
            {
                "ok": True,
                "mock_mode": settings.MOCK_MODE,
                "openai_ready": bool(settings.OPENAI_API_KEY),
                "meta_ready": all(
                    [
                        settings.META_ACCESS_TOKEN,
                        settings.META_AD_ACCOUNT_ID,
                        settings.META_PAGE_ID,
                    ]
                ),
            }
        )


class CreateAdView(APIView):
    def post(self, request):
        image = request.FILES.get("image")
        headline = (request.data.get("headline") or "").strip()
        primary_text = (request.data.get("primary_text") or "").strip()
        target = (request.data.get("target") or "").strip()
        link_url = (request.data.get("link_url") or "").strip()
        try:
            daily_budget = float(request.data.get("daily_budget") or 0)
        except (TypeError, ValueError):
            return Response(
                {"error": "daily_budget must be a number."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if not image:
            return Response(
                {"error": "image is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        ext = image.name.rsplit(".", 1)[-1].lower() if "." in image.name else ""
        if ext not in ALLOWED_EXTS:
            return Response(
                {"error": f"Image must be one of: {', '.join(sorted(ALLOWED_EXTS))}."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if not all([headline, primary_text, target, link_url]) or daily_budget <= 0:
            return Response(
                {"error": "All fields are required and budget must be > 0."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        os.makedirs(settings.MEDIA_ROOT, exist_ok=True)
        saved_name = f"{uuid.uuid4().hex}.{ext}"
        image_path = os.path.join(settings.MEDIA_ROOT, saved_name)
        with open(image_path, "wb") as fh:
            for chunk in image.chunks():
                fh.write(chunk)

        try:
            plan = ai_planner.plan_ad(
                headline=headline,
                primary_text=primary_text,
                target_description=target,
                daily_budget_usd=daily_budget,
                link_url=link_url,
            )
        except Exception as exc:
            return Response(
                {"error": f"AI planning failed: {exc}"},
                status=status.HTTP_502_BAD_GATEWAY,
            )

        try:
            result = meta_client.create_ad(
                image_path=image_path,
                headline=headline,
                primary_text=primary_text,
                link_url=link_url,
                daily_budget_usd=daily_budget,
                plan=plan,
                status="ACTIVE",
            )
        except RuntimeError as exc:
            return Response(
                {"plan": plan, "error": str(exc)},
                status=status.HTTP_400_BAD_REQUEST,
            )
        except Exception as exc:
            return Response(
                {"plan": plan, "error": f"Meta ad creation failed: {exc}"},
                status=status.HTTP_502_BAD_GATEWAY,
            )

        return Response({"plan": plan, "result": result})
