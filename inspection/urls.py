from django.urls import path

from . import views


app_name = "inspection"

urlpatterns = [
    path("placeholder/<str:title>/", views.placeholder, name="placeholder"),
    path("issues/", views.issue_detail_list, name="issue_detail_list"),
    path("issues/new/", views.issue_detail_create, name="issue_detail_create"),
]

