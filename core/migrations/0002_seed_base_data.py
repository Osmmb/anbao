from django.db import migrations


BRANCHES = [
    "道前支行",
    "科技支行",
    "工业园区支行",
    "高新区支行",
    "吴中支行",
    "相城支行",
    "太仓支行",
    "昆山分行",
    "长三角一体化示范区分行",
    "常熟支行",
    "张家港分行",
]


OUTLETS = [
    ("道前支行", "金门路支行"),
    ("高新区支行", "新区枫桥支行"),
    ("工业园区支行", "通园支行"),
]


def forwards(apps, schema_editor):
    Branch = apps.get_model("core", "Branch")
    Outlet = apps.get_model("core", "Outlet")

    branches_by_name = {}
    for name in BRANCHES:
        obj, _ = Branch.objects.get_or_create(name=name, defaults={"is_active": True})
        branches_by_name[name] = obj

    for branch_name, outlet_name in OUTLETS:
        branch = branches_by_name[branch_name]
        Outlet.objects.get_or_create(branch=branch, name=outlet_name, defaults={"is_active": True})


def backwards(apps, schema_editor):
    Branch = apps.get_model("core", "Branch")
    Outlet = apps.get_model("core", "Outlet")

    Outlet.objects.filter(name__in=[x[1] for x in OUTLETS]).delete()
    Branch.objects.filter(name__in=BRANCHES).delete()


class Migration(migrations.Migration):
    dependencies = [
        ("core", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(forwards, backwards),
    ]

