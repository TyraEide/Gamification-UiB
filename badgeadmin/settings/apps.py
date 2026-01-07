from django.apps import AppConfig
from django.db.models.signals import post_migrate


class SettingsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'settings'

    settings = [
        {
            "name": "discord",
            "description": 
                """
                Lets student input their Discord id for Discord integration. 
                Discord functions require the Discord bot and server environment variables to be set.
                """,
            "on": True
        }
    ]

    def ready(self):
        from .signals import initialize_settings
        def wrap_initialize_settings(sender, **kwargs):
            kwargs.update(settings=self.settings)
            initialize_settings(sender, **kwargs)

        post_migrate.connect(wrap_initialize_settings, sender=self)