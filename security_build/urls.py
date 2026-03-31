from django.urls import path

from . import views


app_name = "security_build"

urlpatterns = [
    path("construction/", views.construction_list, name="construction_list"),
    path("construction/new/", views.construction_create, name="construction_create"),
    path("construction/<int:pk>/", views.construction_detail, name="construction_detail"),
    path("renovation/", views.renovation_list, name="renovation_list"),
    path("renovation/new/", views.renovation_create, name="renovation_create"),
    path("cameras/", views.camera_list, name="camera_list"),
    path("alarm/overview/", views.alarm_test_overview, name="alarm_overview"),
    path("alarm/detail/", views.alarm_test_detail, name="alarm_detail"),
    path("attachment/<str:model>/<int:object_id>/upload/", views.attachment_upload, name="attachment_upload"),
]

