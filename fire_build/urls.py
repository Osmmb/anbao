from django.urls import path

from . import views


app_name = "fire_build"

urlpatterns = [
    path("placeholder/<str:title>/", views.placeholder, name="placeholder"),
]

