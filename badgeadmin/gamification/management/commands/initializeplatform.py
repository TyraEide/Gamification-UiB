from django.core.management.base import BaseCommand
from django.core.management import call_command

class Command(BaseCommand):
    help = "Populate the database and create the default staff roles, permission groups and feature settings."

    def add_arguments(self, parser):
        parser.add_argument(
            "--skip-migration", 
            action="store_true", 
            help="Skip database migration"
        )

    def handle(self, *args, **options):
        if not options["skip_migration"]:
            call_command("migrate")
        call_command("update_staffroles")
        call_command("update_permissiongroups")
        call_command("update_featuresettings")