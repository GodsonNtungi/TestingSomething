from django.conf import settings
from django.http import FileResponse, HttpResponse


def spa(request):
    """Serve the built React app's index.html for any non-API route."""
    index_path = settings.FRONTEND_DIST / "index.html"
    if not index_path.exists():
        return HttpResponse(
            "Frontend not built yet. Run `npm install && npm run build` in the "
            "frontend directory.",
            status=503,
            content_type="text/plain",
        )
    return FileResponse(open(index_path, "rb"), content_type="text/html")
