from django.contrib import admin
from django.urls import path, include

from django.views.generic.base import RedirectView # Add this import

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('chartapp.urls')),
    # Add this line to handle automatic browser requests
    path('favicon.ico', RedirectView.as_view(url='/static/favicon.ico')),
]