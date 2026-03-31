from django.contrib import admin

from .models import CheckItem, CheckSheet, Inspection, InspectionItemScore, Issue, IssueDetail


@admin.register(CheckSheet)
class CheckSheetAdmin(admin.ModelAdmin):
    list_display = ("id", "scene", "name", "is_active", "created_at")
    list_filter = ("scene", "is_active")
    search_fields = ("name", "scene")


@admin.register(CheckItem)
class CheckItemAdmin(admin.ModelAdmin):
    list_display = ("id", "sheet", "category", "sub_category", "score", "is_active")
    list_filter = ("sheet", "is_active", "category")
    search_fields = ("point", "category", "sub_category", "method")


@admin.register(Inspection)
class InspectionAdmin(admin.ModelAdmin):
    list_display = ("id", "inspection_type", "branch", "outlet", "inspected_at", "total_score")
    list_filter = ("inspection_type", "inspected_at", "branch")
    search_fields = ("outlet__name", "inspector")


@admin.register(InspectionItemScore)
class InspectionItemScoreAdmin(admin.ModelAdmin):
    list_display = ("id", "inspection", "item", "is_ok", "gained_score")
    list_filter = ("is_ok",)
    search_fields = ("item__point",)


@admin.register(Issue)
class IssueAdmin(admin.ModelAdmin):
    list_display = ("id", "branch", "outlet", "title", "repeat_count", "is_resolved", "created_at")
    list_filter = ("is_resolved", "branch")
    search_fields = ("title", "outlet__name")


@admin.register(IssueDetail)
class IssueDetailAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "place",
        "inspection_project",
        "method",
        "result_ok",
        "score",
        "inspector",
        "reviewer",
        "outlet",
        "created_at",
    )
    list_filter = ("method", "result_ok", "outlet__branch")
    search_fields = ("place", "inspection_project", "key_point", "inspector", "reviewer", "outlet__name")
