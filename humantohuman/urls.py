"""
URL configuration for the HumanAPI (humantohuman) project.

- `/`         -> a small JSON landing page describing the API.
- `/admin/`   -> Django admin.
- `/api/`     -> the REST API (browsable) and all resource endpoints.
- media files are served by Django itself while DEBUG is on.
"""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.http import JsonResponse
from django.urls import path, include


def api_root(request):
    """A friendly welcome mat so hitting the bare domain isn't a 404."""
    return JsonResponse(
        {
            "name": "HumanAPI",
            "description": "A Django REST Framework API for user profiles, "
            "skill paths, courses, quizzes and more.",
            "docs": "See README.md for the full endpoint reference.",
            "browsable_api": request.build_absolute_uri("/api/"),
            "admin": request.build_absolute_uri("/admin/"),
        }
    )


urlpatterns = [
    path("", api_root, name="api-root"),
    path("admin/", admin.site.urls),
    path("api/", include("api.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
