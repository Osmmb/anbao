from django.db import models

from core.models import Outlet, TimeStampedModel


class FireEquipmentLedger(TimeStampedModel):
    """
    消防设备台账
    """

    outlet = models.ForeignKey(Outlet, on_delete=models.PROTECT, verbose_name="网点")
    equipment_type = models.CharField("设备类型", max_length=100)
    location = models.CharField("设备位置", max_length=255)
    commissioning_date = models.DateField("投产时间", null=True, blank=True)
    expected_scrap_date = models.DateField("预计报废时间", null=True, blank=True)
    maintenance_date = models.DateField("维保时间", null=True, blank=True)

    class Meta:
        verbose_name = "消防设备台账"
        verbose_name_plural = "消防设备台账"

    def __str__(self) -> str:
        return f"{self.outlet}-{self.equipment_type}"


class FireInspectionRecord(TimeStampedModel):
    """
    消防点检记录
    """

    equipment = models.ForeignKey(
        FireEquipmentLedger, on_delete=models.PROTECT, verbose_name="设备"
    )
    outlet = models.ForeignKey(Outlet, on_delete=models.PROTECT, verbose_name="归属网点")
    inspection_time = models.DateTimeField("点检时间", db_index=True)
    result = models.CharField("点检结果", max_length=100)

    class Meta:
        verbose_name = "消防点检记录"
        verbose_name_plural = "消防点检记录"

    def __str__(self) -> str:
        return f"{self.inspection_time}-{self.outlet}"


class FireMaintenanceRecord(TimeStampedModel):
    """
    消防设施维保记录
    """

    equipment = models.ForeignKey(
        FireEquipmentLedger, on_delete=models.PROTECT, verbose_name="设备"
    )
    outlet = models.ForeignKey(Outlet, on_delete=models.PROTECT, verbose_name="归属网点")
    record = models.TextField("维保记录")

    class Meta:
        verbose_name = "消防设施维保记录"
        verbose_name_plural = "消防设施维保记录"

    def __str__(self) -> str:
        return f"{self.outlet}-{self.equipment}"


class FireControlRoomStaff(TimeStampedModel):
    """
    消控室人员明细
    """

    name = models.CharField("人员姓名", max_length=100)
    affiliation = models.CharField("人员归属", max_length=200)
    credential_info = models.CharField("人员证件信息", max_length=255, blank=True)
    contact = models.CharField("人员联系方式", max_length=100, blank=True)

    class Meta:
        verbose_name = "消控室人员明细"
        verbose_name_plural = "消控室人员明细"

    def __str__(self) -> str:
        return self.name


class FireControlRoomAccessLog(TimeStampedModel):
    """
    消控室出入记录（先留结构，字段可后续扩充）
    """

    staff = models.ForeignKey(
        FireControlRoomStaff, on_delete=models.PROTECT, verbose_name="人员", null=True, blank=True
    )
    event_time = models.DateTimeField("出入时间", db_index=True)
    direction = models.CharField("方向", max_length=20, blank=True)  # 入/出
    note = models.CharField("备注", max_length=255, blank=True)

    class Meta:
        verbose_name = "消控室出入记录"
        verbose_name_plural = "消控室出入记录"

    def __str__(self) -> str:
        return f"{self.event_time}"
