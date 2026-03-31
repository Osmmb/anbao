from django.db import models

from core.models import Branch, Outlet, TimeStampedModel


class CheckSheet(TimeStampedModel):
    """
    检查表（未来支持上传/维护多个 sheet 场景）
    """

    name = models.CharField("检查表名称", max_length=200)
    scene = models.CharField("场景", max_length=100)  # 办公楼/消控室/在建工程等
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = "检查表"
        verbose_name_plural = "检查表"

    def __str__(self) -> str:
        return f"{self.scene}-{self.name}"


class CheckItem(TimeStampedModel):
    """
    检查要点（按“二级项目/检查方式/分值”建模，便于后续从表格导入）
    """

    sheet = models.ForeignKey(CheckSheet, on_delete=models.CASCADE, related_name="items")
    category = models.CharField("检查大类", max_length=200)
    sub_category = models.CharField("二级项目", max_length=200)
    point = models.CharField("检查要点", max_length=500)
    method = models.CharField("检查方式", max_length=200, blank=True)
    score = models.DecimalField("分值", max_digits=6, decimal_places=2, default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = "检查要点"
        verbose_name_plural = "检查要点"

    def __str__(self) -> str:
        return self.point


class Inspection(TimeStampedModel):
    """
    日常检查/非现场检查/专项检查（专项检查支持临时创建）
    """

    TYPE_SPECIAL = "special"
    TYPE_DAILY = "daily"
    TYPE_OFFSITE = "offsite"
    TYPE_CHOICES = [
        (TYPE_SPECIAL, "专项检查"),
        (TYPE_DAILY, "日常检查"),
        (TYPE_OFFSITE, "非现场检查"),
    ]

    inspection_type = models.CharField("检查类型", max_length=20, choices=TYPE_CHOICES)
    sheet = models.ForeignKey(
        CheckSheet, on_delete=models.PROTECT, verbose_name="检查表", null=True, blank=True
    )
    branch = models.ForeignKey(Branch, on_delete=models.PROTECT, verbose_name="分支行")
    outlet = models.ForeignKey(Outlet, on_delete=models.PROTECT, verbose_name="网点")
    inspected_at = models.DateTimeField("检查时间", db_index=True)
    inspector = models.CharField("检查人员", max_length=100, blank=True)

    total_score = models.DecimalField("总得分", max_digits=8, decimal_places=2, default=0)

    class Meta:
        verbose_name = "检查记录"
        verbose_name_plural = "检查记录"

    def __str__(self) -> str:
        return f"{self.get_inspection_type_display()}-{self.outlet}-{self.inspected_at:%Y-%m-%d}"


class InspectionItemScore(TimeStampedModel):
    """
    检查要点评分（不存在问题则累加分值；有问题=0，并生成问题清单）
    """

    inspection = models.ForeignKey(Inspection, on_delete=models.CASCADE, related_name="scores")
    item = models.ForeignKey(CheckItem, on_delete=models.PROTECT)
    is_ok = models.BooleanField("是否存在问题", default=True)
    gained_score = models.DecimalField("得分", max_digits=6, decimal_places=2, default=0)
    note = models.CharField("说明", max_length=500, blank=True)

    class Meta:
        verbose_name = "评分明细"
        verbose_name_plural = "评分明细"
        constraints = [
            models.UniqueConstraint(fields=["inspection", "item"], name="uniq_inspection_item")
        ]


class Issue(TimeStampedModel):
    """
    问题清单（可做重复性统计：同一问题 key 累计次数）
    """

    branch = models.ForeignKey(Branch, on_delete=models.PROTECT, verbose_name="分支行")
    outlet = models.ForeignKey(Outlet, on_delete=models.PROTECT, verbose_name="网点")
    inspection = models.ForeignKey(
        Inspection, on_delete=models.SET_NULL, null=True, blank=True, related_name="issues"
    )
    title = models.CharField("问题描述", max_length=500)
    repeat_count = models.PositiveIntegerField("重复次数", default=1)
    is_resolved = models.BooleanField("是否整改完成", default=False)

    class Meta:
        verbose_name = "问题清单"
        verbose_name_plural = "问题清单"

    def __str__(self) -> str:
        return self.title


class IssueDetail(TimeStampedModel):
    """
    问题清单明细（基础台账里的可维护表）
    """

    METHOD_ONSITE = "现场"
    METHOD_OFFSITE = "非现场"
    METHOD_CHOICES = [(METHOD_ONSITE, "现场"), (METHOD_OFFSITE, "非现场")]

    place = models.CharField("场所", max_length=200)
    inspection_project = models.CharField("检查项目", max_length=200)
    key_point = models.TextField("检查要点")
    method = models.CharField("检查方式", max_length=20, choices=METHOD_CHOICES)
    result_ok = models.BooleanField("检查结果（是/否）", default=True)
    score = models.DecimalField("分值", max_digits=6, decimal_places=2, default=0)
    inspector = models.CharField("检查人", max_length=100, blank=True)
    reviewer = models.CharField("审核人", max_length=100, blank=True)
    outlet = models.ForeignKey(Outlet, on_delete=models.PROTECT, verbose_name="归属网点")

    APPROVAL_PENDING = "pending"
    APPROVAL_APPROVED = "approved"
    APPROVAL_REJECTED = "rejected"
    APPROVAL_CHOICES = [
        (APPROVAL_PENDING, "待审批"),
        (APPROVAL_APPROVED, "已通过"),
        (APPROVAL_REJECTED, "已驳回"),
    ]
    approval_status = models.CharField(
        "审批状态", max_length=20, choices=APPROVAL_CHOICES, default=APPROVAL_APPROVED, db_index=True
    )
    approval_note = models.CharField("审批备注", max_length=500, blank=True)
    approval_updated_at = models.DateTimeField("审批更新时间", null=True, blank=True)

    class Meta:
        verbose_name = "问题清单明细"
        verbose_name_plural = "问题清单明细"

    def __str__(self) -> str:
        return f"{self.place}-{self.inspection_project}"
