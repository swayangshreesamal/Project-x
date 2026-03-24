"""StyleIQ — Root URL Configuration"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import TemplateView

urlpatterns = [
    # Admin
    path('admin/', admin.site.urls),

    # Landing page
    path('', TemplateView.as_view(template_name='landing.html'), name='landing'),

    # App routes
    path('users/', include('users.urls')),
    path('outfits/', include('outfits.urls')),
    path('wardrobe/', include('wardrobe.urls')),
    path('social/', include('social.urls')),
    path('payments/', include('payments.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
