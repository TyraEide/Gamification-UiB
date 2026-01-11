from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand, CommandError
from django.contrib.contenttypes.models import ContentType
from gamification.models import Setting, SettingPermission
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

        if not deleted_settings and not updated_settings and not created_settings:
            self.stdout.write("    No settings to operate on.")

        with transaction.atomic():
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
                setting_name = setting.get("name")
                setting_description = setting.get("description")
                toggles_models = setting.get("toggles_models")
                create = setting_name in created_settings

                if create:
                    self.stdout.write(f"    Creating setting {setting_name}... ", ending="")
                else:
                    self.stdout.write(f"    Updating setting {setting_name}... ", ending="")
                self.stdout.flush()

                try:
                    result, _ = Setting.objects.update_or_create(name=setting_name, defaults={"description": setting_description})
                    self.stdout.write(self.style.SUCCESS("OK"))
                except Exception as e:
                    if create:
                        raise CommandError(f"Could not create the setting {setting_name} with the following error: {e}")
                    else:
                        raise CommandError(f"Could not update the setting {setting_name} with the following error: {e}")
                    
                old_content_types = {s.content_type for s in SettingPermission.objects.filter(setting=result)}
                
                current_content_types = set()
                try:
                    for model_name in toggles_models:
                        m = apps.get_model(GamificationConfig.name, model_name)
                        ct = ContentType.objects.get_for_model(m)
                        current_content_types.add(ct)
                except LookupError:
                    raise CommandError(f"The app {GamificationConfig.name} does not have a {model_name}")
                
                delete_setting_permissions = old_content_types.difference(current_content_types)
                create_setting_permissions = current_content_types.difference(old_content_types)
                
                # Delete SettingPermission objects that are outdated
                for content_type in delete_setting_permissions:
                    self.stdout.write(f"    Setting {setting_name} no longer toggles model {content_type.model}... ", ending="")
                    try:
                        SettingPermission.objects.filter(setting=result, content_type=content_type).delete()
                        self.stdout.write(self.style.SUCCESS("OK"))
                    except:
                        raise CommandError(f"Could not delete the setting permission for model {content_type.model} and setting {setting_name} with the error", e)


                # Create SettingPermission objects for each permission and group
                for content_type in current_content_types:
                    if content_type in create_setting_permissions:
                        self.stdout.write(f"    Setting {setting_name} toggles the model {content_type.model}... ", ending="")
                        try:
                            SettingPermission.objects.get_or_create(setting=result, content_type=content_type)
                            self.stdout.write(self.style.SUCCESS("OK"))
                        except:
                            raise CommandError(f"Could not create the setting permission for model {content_type.model} and setting {setting_name} with the error", e)