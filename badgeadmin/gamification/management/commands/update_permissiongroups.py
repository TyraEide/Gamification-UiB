
from gamification.management.config.group_defaults import GROUP_DEFAULT_PERMISSIONS
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from gamification.apps import GamificationConfig
from django.db import transaction
from django.apps import apps

class Command(BaseCommand):
    help = "Creates and updates permission groups for the application."
    
    def handle(self, *args, **options):
        self.stdout.write(self.style.MIGRATE_HEADING("Operations to perform:"))

        old_groups = {group.name for group in Group.objects.all()}
        current_groups = {group for group in GROUP_DEFAULT_PERMISSIONS}

        deleted_groups = old_groups.difference(current_groups)
        updated_groups = old_groups.intersection(current_groups)
        created_groups = current_groups.difference(old_groups)

        self.stdout.write(self.style.MIGRATE_LABEL("    Delete groups: ") + (", ".join(sorted({n for n in deleted_groups})) or "(none)"))
        self.stdout.write(self.style.MIGRATE_LABEL("    Create groups: ") + (", ".join(sorted({n for n in created_groups})) or "(none)"))
        self.stdout.write(self.style.MIGRATE_LABEL("    Update groups: ") + (", ".join(sorted({n for n in updated_groups})) or "(none)"))

        self.stdout.write(self.style.MIGRATE_HEADING("Running operations:"))

        if not deleted_groups and not updated_groups and not created_groups:
            self.stdout.write("    No groups to operate on.")

        # Delete groups that are outdated
        for group in deleted_groups:
            self.stdout.write(f"    Deleting group {group}... ", ending="")
            self.stdout.flush()
            try:
                Group.objects.filter(name=group).delete()
                self.stdout.write(self.style.SUCCESS("OK"))
            except Exception as e:
                raise CommandError(f"Could not delete the groups {group} with the error", e)
            

        # Create or update groups that are new or changed
        for group_name, info in GROUP_DEFAULT_PERMISSIONS.items():
            create = group_name in created_groups
            
            if create:
                self.stdout.write(f"    Creating group {group_name}... ", ending="")
            else:
                self.stdout.write(f"    Updating group {group_name}... ", ending="")

            self.stdout.flush()
            with transaction.atomic():
                try:
                    group, _ = Group.objects.update_or_create(name=group_name)
                    self.stdout.write(self.style.SUCCESS("OK"))
                except Exception as e:
                    if create:
                        raise CommandError(f"Could not create the setting {group_name} with the following error: {e}")
                    else:
                        raise CommandError(f"Could not update the setting {group_name} with the following error: {e}")

                self.stdout.write(f"    Clearing all old permissions for {group_name}... ", ending="")
                self.stdout.flush()
                try:
                    group.permissions.clear()
                    self.stdout.write(self.style.SUCCESS("OK"))
                except Exception as e:
                    raise CommandError(f"Could not clear the permissions for group {group_name} with the following error: {e}")

                for model_name, perms in info.items():
                    model = apps.get_model(GamificationConfig.name, model_name)
                    content_type = ContentType.objects.get_for_model(model)
                    if len(perms) == 0:
                        self.stdout.write(f"    No permissions to add for {group_name}")
                    for perm in perms:
                        if perm == "ALL":
                            self.stdout.write(f"    Adding all permissions for {model_name.lower()} to {group_name}... ", ending="")
                            self.stdout.flush()
                            try:
                                group_perms = Permission.objects.filter(content_type=content_type)
                                self.stdout.write(self.style.SUCCESS("OK"))
                            except Exception as e:
                                raise CommandError(f"Could not add all permissions for model {model_name.lower()} to group {group_name} with the following error: {e}")

                        else:
                            self.stdout.write(f"    Adding permission {perm}_{model_name.lower()} to {group_name}... ", ending="")
                            self.stdout.flush()
                            try:
                                group_perms = Permission.objects.filter(content_type=content_type, codename=f"{perm}_{model_name.lower()}")
                                self.stdout.write(self.style.SUCCESS("OK"))
                            except Exception as e:
                                raise CommandError(f"Could not add permission {perm}_{model_name.lower()} for model {model_name.lower()} to group {group_name} with the following error: {e}")

                        group.permissions.add(*group_perms)