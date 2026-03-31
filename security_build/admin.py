from django.contrib import admin

from .models import (
    AlarmTerminal,
    AlarmTestRecord,
    Camera,
    ConstructionProject,
    OutletDefenseRegister,
    RenovationPlan,
)

@admin.register(ConstructionProject)
class ConstructionProjectAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "branch", "start_date", "expected_end_date", "location")
    list_filter = ("branch",)
    search_fields = ("name", "location")


@admin.register(RenovationPlan)
class RenovationPlanAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "branch", "expected_start_date")
    list_filter = ("branch",)
    search_fields = ("name",)


@admin.register(AlarmTerminal)
class AlarmTerminalAdmin(admin.ModelAdmin):
    list_display = ("id", "code", "branch", "outlet", "is_active")
    list_filter = ("is_active", "branch")
    search_fields = ("code", "outlet__name")


@admin.register(AlarmTestRecord)
class AlarmTestRecordAdmin(admin.ModelAdmin):
    list_display = ("id", "test_date", "terminal", "test_type", "content", "result")
    list_filter = ("result", "test_date", "terminal__branch")
    search_fields = ("terminal__code", "test_type", "content")


@admin.register(Camera)
class CameraAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "outlet",
        "ip_address",
        "commissioning_date",
        "last_maintenance_date",
        "stream_url",
    )
    list_filter = ("outlet__branch",)
    search_fields = ("outlet__name", "ip_address")



@admin.register(OutletDefenseRegister)
class OutletDefenseRegisterAdmin(admin.ModelAdmin):
    list_display = ("id", "outlet", "created_at", "updated_at")
    search_fields = ("outlet__name",)
