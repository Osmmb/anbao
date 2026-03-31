from django.shortcuts import render
from django.contrib.auth.decorators import login_required


def placeholder(request, title: str):
    return render(request, "core/placeholder.html", {"title": title})


from django.shortcuts import redirect
from django.urls import reverse

from core.models import Outlet
from core.views import _create_approval_request_for_object, _user_submission_level
from .models import IssueDetail


def issue_detail_list(request):
    items = IssueDetail.objects.select_related("outlet", "outlet__branch").order_by("-id")
    return render(request, "inspection/issue_detail_list.html", {"items": items})


@login_required
def issue_detail_create(request):
    if request.method == "POST":
        data = request.POST
        required = ["place", "inspection_project", "key_point", "method", "score", "outlet_id"]
        if any(not data.get(k, "").strip() for k in required):
            return render(
                request,
                "inspection/issue_detail_form.html",
                {
                    "error": "请把必填项填写完整。",
                    "data": data,
                    "outlets": Outlet.objects.filter(is_active=True).select_related("branch").order_by("name"),
                },
            )
        obj = IssueDetail.objects.create(
            place=data["place"].strip(),
            inspection_project=data["inspection_project"].strip(),
            key_point=data["key_point"].strip(),
            method=data["method"].strip(),
            result_ok=(data.get("result_ok") == "true"),
            score=data["score"].strip(),
            inspector=data.get("inspector", "").strip(),
            reviewer=data.get("reviewer", "").strip(),
            outlet_id=data["outlet_id"],
            approval_status=IssueDetail.APPROVAL_PENDING,
        )
        _create_approval_request_for_object(
            user=request.user,
            instance=obj,
            submission_level=_user_submission_level(request.user),
            note="",
        )
        return redirect(reverse("inspection:issue_detail_list"))

    return render(
        request,
        "inspection/issue_detail_form.html",
        {"outlets": Outlet.objects.filter(is_active=True).select_related("branch").order_by("name")},
    )
