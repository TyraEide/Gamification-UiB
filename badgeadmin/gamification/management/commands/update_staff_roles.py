from django.core.management.base import BaseCommand, CommandError
from gamification.management.config.group_defaults import STAFF_ROLES
from gamification.models import StaffRole

class Command(BaseCommand):
    help="Creates staff roles for the application if they do not already exist."
    
    def handle(self, *args, **options):
        self.stdout.write(self.style.MIGRATE_HEADING("Operations to perform"))

        old_roles = {role.role for role in StaffRole.objects.all()}
        current_roles = {role for role in STAFF_ROLES}

        deleted_roles = old_roles.difference(current_roles)
        created_roles = current_roles.difference(old_roles)
        
        self.stdout.write(self.style.MIGRATE_LABEL("    Delete roles: ") + (", ".join(sorted({n for n in deleted_roles})) or "(none)"))
        self.stdout.write(self.style.MIGRATE_LABEL("    Create roles: ") + (", ".join(sorted({n for n in created_roles})) or "(none)"))

        self.stdout.write(self.style.MIGRATE_HEADING("Running operations:"))

        if not deleted_roles and not created_roles:
            self.stdout.write("    No staff roles to operate on.")

        # Delete groups that are outdated
        for role in deleted_roles:
            self.stdout.write(f"    Deleting staff role {role}... ", ending="")
            self.stdout.flush()
            try:
                StaffRole.objects.filter(name=role).delete()
            except Exception as e:
                raise CommandError(f"\nCould not delete the staff role {role} with the error", e)
            self.stdout.write(self.style.SUCCESS("OK"))
        
        # Create new staff roles
        for role_name in STAFF_ROLES:
            create = role_name in created_roles

            try:
                _, create = StaffRole.objects.get_or_create(role=role_name)
                if create:
                    self.stdout.write(self.style.SUCCESS("OK"))
            except Exception as e:
                if create:
                    raise CommandError(f"\nCould not create the staff role {role_name} with the following error: {e}")                


