from django.db import models

from core.models import Branch, Outlet, TimeStampedModel


class ConstructionProject(TimeStampedModel):
    """
    在建工程
    """

    name = models.CharField("名称", max_length=200)
    start_date = models.DateField("开始时间")
    expected_end_date = models.DateField("预计结束时间")
    location = models.CharField("施工地点", max_length=255)
    branch = models.ForeignKey(Branch, on_delete=models.PROTECT, verbose_name="归属分支行")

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
        verbose_name = "在建工程"
        verbose_name_plural = "在建工程"

    def __str__(self) -> str:
        return self.name


class RenovationPlan(TimeStampedModel):
    """
    改造计划明细（字段与在建工程类似，但更精简）
    """

    name = models.CharField("名称", max_length=200)
    branch = models.ForeignKey(Branch, on_delete=models.PROTECT, verbose_name="归属分支行")
    expected_start_date = models.DateField("预计开始时间")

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
        verbose_name = "改造计划明细"
        verbose_name_plural = "改造计划明细"

    def __str__(self) -> str:
        return self.name


class AlarmTerminal(TimeStampedModel):
    """
    报警终端（用于覆盖数/覆盖率口径：总点位数=终端数量）
    """

    code = models.CharField("终端编号", max_length=100, unique=True)
    branch = models.ForeignKey(Branch, on_delete=models.PROTECT, verbose_name="归属分支行")
    outlet = models.ForeignKey(
        Outlet, on_delete=models.PROTECT, verbose_name="归属网点", null=True, blank=True
    )
    is_active = models.BooleanField("是否在用", default=True)

    class Meta:
        verbose_name = "报警终端"
        verbose_name_plural = "报警终端"

    def __str__(self) -> str:
        return self.code


class AlarmTestRecord(TimeStampedModel):
    """
    报警测试明细
    """

    RESULT_SUCCESS = "success"
    RESULT_FAIL = "fail"
    RESULT_CHOICES = [
        (RESULT_SUCCESS, "成功"),
        (RESULT_FAIL, "失败"),
    ]

    test_date = models.DateField("测试日期", db_index=True)
    terminal = models.ForeignKey(AlarmTerminal, on_delete=models.PROTECT, verbose_name="报警终端")
    test_type = models.CharField("测试类型", max_length=100)
    content = models.CharField("测试内容", max_length=255)
    result = models.CharField("测试结果", max_length=20, choices=RESULT_CHOICES)

    class Meta:
        verbose_name = "报警测试明细"
        verbose_name_plural = "报警测试明细"
        indexes = [
            models.Index(fields=["test_date", "result"]),
        ]

    def __str__(self) -> str:
        return f"{self.test_date}-{self.terminal}-{self.test_type}"


class Camera(TimeStampedModel):
    """
    摄像头明细
    """

    outlet = models.ForeignKey(Outlet, on_delete=models.PROTECT, verbose_name="归属网点")
    ip_address = models.GenericIPAddressField("IP地址")
    commissioning_date = models.DateField("投产时间", null=True, blank=True)
    last_maintenance_date = models.DateField("最近保养时间", null=True, blank=True)
    stream_url = models.URLField("探头查看地址", blank=True)

    class Meta:
        verbose_name = "摄像头"
        verbose_name_plural = "摄像头"

    @property
    def branch(self) -> Branch:
        return self.outlet.branch

    def __str__(self) -> str:
        return f"{self.outlet}-{self.ip_address}"


class OutletDefenseRegister(TimeStampedModel):
    """
    网点物技防登记（按网点梳理：物防信息 + 技防信息）
    """

    outlet = models.OneToOneField(Outlet, on_delete=models.PROTECT, verbose_name="网点信息")
    physical_defense = models.TextField("物防信息", blank=True)
    technical_defense = models.TextField("技防信息", blank=True)

    class Meta:
        verbose_name = "网点物技防登记"
        verbose_name_plural = "网点物技防登记"

    def __str__(self) -> str:
        return str(self.outlet)
