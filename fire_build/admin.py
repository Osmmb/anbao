from django.contrib import admin

from .models import (
    FireControlRoomAccessLog,
    FireControlRoomStaff,
    FireEquipmentLedger,
    FireInspectionRecord,
    FireMaintenanceRecord,
)


@admin.register(FireEquipmentLedger)
class FireEquipmentLedgerAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "outlet",
        "equipment_type",
        "location",
        "commissioning_date",
        "expected_scrap_date",
        "maintenance_date",
    )
    list_filter = ("outlet__branch", "equipment_type")
    search_fields = ("outlet__name", "equipment_type", "location")


@admin.register(FireInspectionRecord)
class FireInspectionRecordAdmin(admin.ModelAdmin):
    list_display = ("id", "equipment", "outlet", "inspection_time", "result")
    list_filter = ("inspection_time", "outlet__branch")
    search_fields = ("equipment__equipment_type", "outlet__name", "result")


@admin.register(FireMaintenanceRecord)
class FireMaintenanceRecordAdmin(admin.ModelAdmin):
    list_display = ("id", "equipment", "outlet", "created_at")
    list_filter = ("outlet__branch",)
    search_fields = ("equipment__equipment_type", "outlet__name", "record")


@admin.register(FireControlRoomStaff)
class FireControlRoomStaffAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "affiliation", "contact")
    search_fields = ("name", "affiliation", "contact")


@admin.register(FireControlRoomAccessLog)
class FireControlRoomAccessLogAdmin(admin.ModelAdmin):
    list_display = ("id", "event_time", "staff", "direction", "note")
    list_filter = ("event_time",)
    search_fields = ("note", "direction", "staff__name")
