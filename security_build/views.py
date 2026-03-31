import datetime as dt

from django.contrib.auth.decorators import login_required
from django.contrib.contenttypes.models import ContentType
from django.db.models import Count, Q
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from core.models import Attachment, Branch
from core.views import _create_approval_request_for_object, _user_submission_level
from .models import (
    AlarmTerminal,
    AlarmTestRecord,
    Camera,
    ConstructionProject,
    RenovationPlan,
)


def construction_list(request):
    items = ConstructionProject.objects.select_related("branch").order_by("-start_date", "-id")
    return render(request, "security_build/construction_list.html", {"items": items})


def construction_detail(request, pk: int):
    obj = get_object_or_404(ConstructionProject.objects.select_related("branch"), pk=pk)
    attachments = Attachment.objects.filter(
        content_type=ContentType.objects.get_for_model(ConstructionProject), object_id=obj.id
    ).order_by("-created_at")
    return render(
        request,
        "security_build/construction_detail.html",
        {"obj": obj, "attachments": attachments},
    )


@login_required
def construction_create(request):
    if request.method == "POST":
        name = request.POST.get("name", "").strip()
        start_date = request.POST.get("start_date", "").strip()
        expected_end_date = request.POST.get("expected_end_date", "").strip()
        location = request.POST.get("location", "").strip()
        branch_id = request.POST.get("branch_id", "").strip()

        if not (name and start_date and expected_end_date and location and branch_id):
            return render(
                request,
                "security_build/construction_form.html",
                {
                    "branches": Branch.objects.filter(is_active=True).order_by("name"),
                    "error": "请把必填项填写完整。",
                    "data": request.POST,
                },
            )

        obj = ConstructionProject.objects.create(
            name=name,
            start_date=start_date,
            expected_end_date=expected_end_date,
            location=location,
            branch_id=branch_id,
            approval_status=ConstructionProject.APPROVAL_PENDING,
        )
        _create_approval_request_for_object(
            user=request.user,
            instance=obj,
            submission_level=_user_submission_level(request.user),
            note="",
        )
        return redirect(reverse("security_build:construction_detail", kwargs={"pk": obj.id}))

    return render(
        request,
        "security_build/construction_form.html",
        {"branches": Branch.objects.filter(is_active=True).order_by("name")},
    )


def attachment_upload(request, model: str, object_id: int):
    model_map = {
        "construction": ConstructionProject,
        "renovation": RenovationPlan,
        "outlet": None,
    }
    Model = model_map.get(model)
    if model == "outlet":
        from core.models import Outlet

        target = get_object_or_404(Outlet, pk=object_id)
    else:
        if Model is None:
            raise Http404
        target = get_object_or_404(Model, pk=object_id)

    if request.method != "POST":
        return redirect(request.META.get("HTTP_REFERER", reverse("core:home")))

    f = request.FILES.get("file")
    if not f:
        return redirect(request.META.get("HTTP_REFERER", reverse("core:home")))

    Attachment.objects.create(
        content_object=target,
        category=request.POST.get("category", "").strip(),
        title=request.POST.get("title", "").strip(),
        file=f,
        uploaded_by=request.user if request.user.is_authenticated else None,
    )
    return redirect(request.META.get("HTTP_REFERER", reverse("core:home")))


def renovation_list(request):
    items = RenovationPlan.objects.select_related("branch").order_by("-expected_start_date", "-id")
    return render(request, "security_build/renovation_list.html", {"items": items})


@login_required
def renovation_create(request):
    if request.method == "POST":
        name = request.POST.get("name", "").strip()
        expected_start_date = request.POST.get("expected_start_date", "").strip()
        branch_id = request.POST.get("branch_id", "").strip()
        if not (name and expected_start_date and branch_id):
            return render(
                request,
                "security_build/renovation_form.html",
                {
                    "branches": Branch.objects.filter(is_active=True).order_by("name"),
                    "error": "请把必填项填写完整。",
                    "data": request.POST,
                },
            )
        obj = RenovationPlan.objects.create(
            name=name,
            expected_start_date=expected_start_date,
            branch_id=branch_id,
            approval_status=RenovationPlan.APPROVAL_PENDING,
        )
        _create_approval_request_for_object(
            user=request.user,
            instance=obj,
            submission_level=_user_submission_level(request.user),
            note="",
        )
        return redirect(reverse("security_build:renovation_list"))

    return render(
        request,
        "security_build/renovation_form.html",
        {"branches": Branch.objects.filter(is_active=True).order_by("name")},
    )


def camera_list(request):
    items = Camera.objects.select_related("outlet", "outlet__branch").order_by("-id")
    return render(request, "security_build/camera_list.html", {"items": items})


def alarm_test_overview(request):
    """
    覆盖数：分支行涉及到的报警终端（点位）数量
    覆盖率：成功测试点位 / 总点位数（失败不计入成功点位）
    """

    today = dt.date.today()
    year = int(request.GET.get("year", today.year))
    month = int(request.GET.get("month", today.month))
    month_start = dt.date(year, month, 1)
    next_month = (month_start.replace(day=28) + dt.timedelta(days=4)).replace(day=1)
    month_end = next_month - dt.timedelta(days=1)

    quarter = (month - 1) // 3 + 1
    quarter_start_month = (quarter - 1) * 3 + 1
    quarter_start = dt.date(year, quarter_start_month, 1)
    quarter_end_month = quarter_start_month + 2
    quarter_end_base = dt.date(year, quarter_end_month, 1)
    quarter_end_next = (quarter_end_base.replace(day=28) + dt.timedelta(days=4)).replace(day=1)
    quarter_end = quarter_end_next - dt.timedelta(days=1)

    totals = (
        AlarmTerminal.objects.filter(is_active=True)
        .values("branch_id")
        .annotate(total_points=Count("id"))
    )
    totals_by_branch = {x["branch_id"]: x["total_points"] for x in totals}

    def success_points(date_from: dt.date, date_to: dt.date):
        qs = (
            AlarmTestRecord.objects.filter(
                test_date__gte=date_from,
                test_date__lte=date_to,
                result=AlarmTestRecord.RESULT_SUCCESS,
                terminal__is_active=True,
            )
            .values("terminal__branch_id")
            .annotate(success_points=Count("terminal_id", distinct=True))
        )
        return {x["terminal__branch_id"]: x["success_points"] for x in qs}

    month_success = success_points(month_start, month_end)
    quarter_success = success_points(quarter_start, quarter_end)

    rows = []
    for b in Branch.objects.filter(is_active=True).order_by("name"):
        total = totals_by_branch.get(b.id, 0)
        m_ok = month_success.get(b.id, 0)
        q_ok = quarter_success.get(b.id, 0)
        rows.append(
            {
                "branch": b,
                "month_total": total,
                "month_ok": m_ok,
                "month_rate": (m_ok / total) if total else None,
                "quarter_total": total,
                "quarter_ok": q_ok,
                "quarter_rate": (q_ok / total) if total else None,
            }
        )

    return render(
        request,
        "security_build/alarm_overview.html",
        {
            "rows": rows,
            "year": year,
            "month": month,
            "month_start": month_start,
            "month_end": month_end,
            "quarter": quarter,
            "quarter_start": quarter_start,
            "quarter_end": quarter_end,
        },
    )


def alarm_test_detail(request):
    items = (
        AlarmTestRecord.objects.select_related("terminal", "terminal__branch", "terminal__outlet")
        .order_by("-test_date", "-id")
        .all()
    )
    q = request.GET.get("q", "").strip()
    if q:
        items = items.filter(
            Q(test_type__icontains=q)
            | Q(content__icontains=q)
            | Q(terminal__code__icontains=q)
            | Q(terminal__branch__name__icontains=q)
            | Q(terminal__outlet__name__icontains=q)
        )
    return render(request, "security_build/alarm_detail.html", {"items": items, "q": q})
