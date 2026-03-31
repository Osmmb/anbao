import datetime as dt

from django.db import migrations


def forwards(apps, schema_editor):
    Branch = apps.get_model("core", "Branch")
    ConstructionProject = apps.get_model("security_build", "ConstructionProject")

    try:
        branch = Branch.objects.get(name="道前支行")
    except Branch.DoesNotExist:
        return

    ConstructionProject.objects.get_or_create(
        name="同津路消防改造",
        defaults={
            "start_date": dt.date(2026, 3, 31),
            "expected_end_date": dt.date(2026, 5, 31),
            "location": "姑苏区留园路338号",
            "branch_id": branch.id,
        },
    )


def backwards(apps, schema_editor):
    ConstructionProject = apps.get_model("security_build", "ConstructionProject")
    ConstructionProject.objects.filter(name="同津路消防改造").delete()


class Migration(migrations.Migration):
    dependencies = [
        ("core", "0002_seed_base_data"),
        ("security_build", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(forwards, backwards),
    ]

