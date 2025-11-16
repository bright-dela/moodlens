from django.urls import path
from . import views

urlpatterns = [
    path("", views.mood_list_create, name="mood_list_create"),
    path("<int:pk>/", views.mood_detail_delete, name="mood_detail_delete"),
]
