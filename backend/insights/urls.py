from django.urls import path
from . import views

urlpatterns = [
    path("weekly", views.weekly_insights, name="weekly_insights"),
    path("monthly", views.monthly_insights, name="monthly_insights"),
    path("triggers", views.trigger_insights, name="trigger_insights"),
    path("recommendations", views.recommendations, name="recommendations"),
]
