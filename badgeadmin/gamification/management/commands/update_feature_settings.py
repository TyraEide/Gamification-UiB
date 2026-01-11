from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand, CommandError
from django.contrib.contenttypes.models import ContentType
from gamification.models import Setting
from gamification.apps import GamificationConfig
from django.db import transaction
from django.apps import apps
from gamification.management.config.feature_settings import FEATURE_SETTINGS


class Command(BaseCommand):
    help = "Creates or upates the feature settings for the application. All settings are on by default. The command does not change the status of existing settings."  
    
    def handle(self, *args, **options):
        self.stdout.write(self.style.MIGRATE_HEADING("Operations to perform:"))

        old_settings = {setting.name for setting in Setting.objects.all()}
        current_settings = {setting.get("name") for setting in FEATURE_SETTINGS}
        
        deleted_settings = old_settings.difference(current_settings)
        updated_settings = old_settings.intersection(current_settings)
        created_settings = current_settings.difference(old_settings)

        self.stdout.write(self.style.MIGRATE_LABEL("    Delete settings: ") + (", ".join(sorted({n for n in deleted_settings})) or "(none)"))
        self.stdout.write(self.style.MIGRATE_LABEL("    Create settings: ") + (", ".join(sorted({n for n in created_settings})) or "(none)"))
        self.stdout.write(self.style.MIGRATE_LABEL("    Update settings: ") + (", ".join(sorted({n for n in updated_settings})) or "(none)"))

        self.stdout.write(self.style.MIGRATE_HEADING("Running operations:"))

        if not deleted_settings and not deleted_settings and not deleted_settings:
            self.stdout.write("    No settings to operate on.")

        # Delete settings that are outdated
        for setting in deleted_settings:
            self.stdout.write(f"    Deleting setting {setting}... ", ending="")
            self.stdout.flush()
            try:
                Setting.objects.filter(name=setting).delete()
            except Exception as e:
                raise CommandError(f"Could not delete the setting {setting} with the error", e)
            self.stdout.write(self.style.SUCCESS("OK"))
            
        # Create or update settings that are new or changed
        for setting in FEATURE_SETTINGS:
            name = setting.get("name")
            description = setting.get("description")
            create = name in created_settings

            # toggles_models = setting.get("toggles_models")

            if create:
                self.stdout.write(f"    Creating setting {name}... ", ending="")
            else:
                self.stdout.write(f"    Updating setting {name}... ", ending="")

            self.stdout.flush()

            try:
                with transaction.atomic():
                    Setting.objects.update_or_create(name=name, defaults={"description": description})

                    # all_groups = Group.objects.all()

                    # for model_name in toggles_models:
                    #     model = apps.get_model(GamificationConfig.name, model_name)
                    #     content_type = ContentType.objects.get_for_model(model)
                    #     permissions = Permission.objects.filter(content_type=content_type)

                    #     for group in all_groups:
                    #         group.permissions.add(*permissions)
                    self.stdout.write(self.style.SUCCESS("OK"))

            except Exception as e:
                if create:
                    raise CommandError(f"\nCould not create the setting {name} with the following error: {e}")
                else:
                    raise CommandError(f"\nCould not update the setting {name} with the following error: {e}")

