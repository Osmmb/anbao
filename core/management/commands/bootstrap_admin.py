from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Create an initial admin user if none exists."

    def add_arguments(self, parser):
        parser.add_argument("--username", default="admin")
        parser.add_argument("--password", default="admin123456")
        parser.add_argument("--email", default="")

    def handle(self, *args, **options):
        User = get_user_model()
        if User.objects.filter(is_superuser=True).exists():
            self.stdout.write(self.style.SUCCESS("Superuser already exists; skipped."))
            return

        username = options["username"]
        password = options["password"]
        email = options["email"]
        User.objects.create_superuser(username=username, password=password, email=email)
        self.stdout.write(
            self.style.SUCCESS(f"Created superuser: {username} / {password} (please change ASAP)")
        )

