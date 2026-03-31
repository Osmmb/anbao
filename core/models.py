from django.conf import settings
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType
from django.db import models
from django.utils import timezone


class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True, db_index=True)

    class Meta:
        abstract = True


class Branch(TimeStampedModel):
    """
    分支行（归属大类），用于下拉选择和汇总统计。
    """

    name = models.CharField(max_length=100, unique=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = "分支行"
        verbose_name_plural = "分支行"

    def __str__(self) -> str:
        return self.name


class Outlet(TimeStampedModel):
    """
    网点明细（基础数据）。
    """

    branch_line_no = models.CharField("网点行号", max_length=50, blank=True)
    name = models.CharField("网点名称", max_length=200)
    outlet_type = models.CharField("网点类型", max_length=100, blank=True)
    current_status = models.CharField("当前状态", max_length=100, blank=True)
    opening_date = models.DateField("开业时间", null=True, blank=True)
    branch = models.ForeignKey(Branch, on_delete=models.PROTECT, related_name="outlets")
    address = models.CharField(max_length=255, blank=True)
    is_active = models.BooleanField(default=True)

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
        verbose_name = "网点"
        verbose_name_plural = "网点"
        constraints = [
            models.UniqueConstraint(fields=["branch", "name"], name="uniq_outlet_branch_name")
        ]

    def __str__(self) -> str:
        return f"{self.branch}-{self.name}"


def attachment_upload_to(instance: "Attachment", filename: str) -> str:
    return f"attachments/{instance.created_at:%Y/%m}/{filename}"


class Attachment(TimeStampedModel):
    """
    通用附件：可挂载到任何业务表（动火证、施工许可证、图纸、消防合格证等）。
    """

    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    object_id = models.PositiveBigIntegerField()
    content_object = GenericForeignKey("content_type", "object_id")

    category = models.CharField(max_length=100, blank=True)
    title = models.CharField(max_length=200, blank=True)
    file = models.FileField(upload_to=attachment_upload_to)
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )

    class Meta:
        verbose_name = "附件"
        verbose_name_plural = "附件"
        indexes = [
            models.Index(fields=["content_type", "object_id"]),
        ]

    def __str__(self) -> str:
        return self.title or self.file.name


class StaffContact(TimeStampedModel):
    """
    人员通信：行名/行号/职务/姓名/固话/移动电话
    """

    line_name = models.CharField("行名", max_length=200, blank=True)
    line_no = models.CharField("行号", max_length=50, blank=True)
    job_title = models.CharField("职务", max_length=100, blank=True)
    name = models.CharField("姓名", max_length=100)
    landline = models.CharField("固话", max_length=50, blank=True)
    mobile = models.CharField("移动电话", max_length=50, blank=True)
    branch = models.ForeignKey(Branch, on_delete=models.PROTECT, null=True, blank=True, verbose_name="分支行")
    outlet = models.ForeignKey(Outlet, on_delete=models.PROTECT, null=True, blank=True, verbose_name="归属网点")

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
        verbose_name = "人员通信"
        verbose_name_plural = "人员通信"

    def __str__(self) -> str:
        return self.name


class ApprovalLevel(models.TextChoices):
    OUTLET = "outlet", "网点级"
    DISTRICT = "district", "区级"
    CITY = "city", "市级"


def default_reviewer_group_for_level(level: str) -> str:
    if level == ApprovalLevel.OUTLET:
        return "approval_outlet"
    if level == ApprovalLevel.DISTRICT:
        return "approval_district"
    return "approval_city"


class ApprovalWorkflow(models.Model):
    """
    审批流程配置：针对某个内容类型（网点/人员/后续安防台账等）
    """

    content_type = models.OneToOneField(ContentType, on_delete=models.CASCADE, unique=True)
    name = models.CharField(max_length=200, blank=True)

    class Meta:
        verbose_name = "审批流程"
        verbose_name_plural = "审批流程"

    def __str__(self) -> str:
        return self.name or self.content_type


class ApprovalWorkflowStep(models.Model):
    workflow = models.ForeignKey(ApprovalWorkflow, on_delete=models.CASCADE, related_name="steps")
    level = models.CharField(max_length=20, choices=ApprovalLevel.choices)
    sequence = models.PositiveIntegerField("顺序", default=1)

    class Meta:
        verbose_name = "审批步骤"
        verbose_name_plural = "审批步骤"
        constraints = [
            models.UniqueConstraint(fields=["workflow", "sequence"], name="uniq_workflow_sequence")
        ]
        ordering = ["sequence"]

    def __str__(self) -> str:
        return f"{self.workflow} - {self.get_level_display()}({self.sequence})"


class ApprovalRequest(TimeStampedModel):
    """
    一次“申请审批”。会产生 1..N 个 ApprovalRequestStep（例如仅市级=1 步，或区+市=2 步）。
    """

    STATUS_PENDING = "pending"
    STATUS_IN_REVIEW = "in_review"
    STATUS_APPROVED = "approved"
    STATUS_REJECTED = "rejected"
    STATUS_CANCELLED = "cancelled"
    STATUS_CHOICES = [
        (STATUS_PENDING, "待处理"),
        (STATUS_IN_REVIEW, "审批中"),
        (STATUS_APPROVED, "已通过"),
        (STATUS_REJECTED, "已驳回"),
        (STATUS_CANCELLED, "已取消"),
    ]

    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    object_id = models.PositiveBigIntegerField()
    content_object = GenericForeignKey("content_type", "object_id")

    workflow = models.ForeignKey(
        ApprovalWorkflow, on_delete=models.SET_NULL, null=True, blank=True, related_name="requests"
    )

    requested_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    submission_level = models.CharField(
        "提交层级",
        max_length=20,
        choices=ApprovalLevel.choices,
        default=ApprovalLevel.DISTRICT,
        db_index=True,
    )
    status = models.CharField("状态", max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING, db_index=True)
    submitted_at = models.DateTimeField("提交时间", default=timezone.now, db_index=True)
    note = models.CharField("申请备注", max_length=500, blank=True)

    class Meta:
        verbose_name = "审批申请"
        verbose_name_plural = "审批申请"
        indexes = [
            models.Index(fields=["content_type", "object_id"]),
        ]

    def __str__(self) -> str:
        return f"ApprovalRequest({self.id}) - {self.content_type} - {self.status}"


class ApprovalRequestStep(models.Model):
    STATUS_PENDING = "pending"
    STATUS_APPROVED = "approved"
    STATUS_REJECTED = "rejected"
    STATUS_CHOICES = [
        (STATUS_PENDING, "待审批"),
        (STATUS_APPROVED, "通过"),
        (STATUS_REJECTED, "驳回"),
    ]

    request = models.ForeignKey(ApprovalRequest, on_delete=models.CASCADE, related_name="steps")
    level = models.CharField(max_length=20, choices=ApprovalLevel.choices)
    sequence = models.PositiveIntegerField("顺序")

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING, db_index=True)
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    reviewed_at = models.DateTimeField(null=True, blank=True, db_index=True)
    note = models.CharField("审批备注", max_length=500, blank=True)

    class Meta:
        verbose_name = "审批步骤记录"
        verbose_name_plural = "审批步骤记录"
        constraints = [
            models.UniqueConstraint(fields=["request", "sequence"], name="uniq_request_step_sequence")
        ]
        ordering = ["sequence"]

    def __str__(self) -> str:
        return f"Step({self.request_id}) {self.get_level_display()} {self.status}"
