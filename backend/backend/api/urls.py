# backend/urls.py (Main Project URL Configuration)

from django.contrib import admin
from django.urls import path, include 
# 🔑 FIX 1: Yahaan 'include' import karna zaroori hai

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # 🔑 FIX 2: Saare API endpoints ko project ke root path par include karein
    # Isse /profile/, /tasks/ jaise URLs mil jayenge.
    path('', include('api.urls')), 
]