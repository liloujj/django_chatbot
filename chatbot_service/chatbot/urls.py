from django.urls import path
from . import views

urlpatterns = [
    path('health/', views.health_check),
    path('translate/', views.translate_api),  # ← ici
    path('summarize/', views.summarize_text),
]
