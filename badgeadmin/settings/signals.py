from django.db import transaction
from .models import Setting

def initialize_settings(sender, **kwargs):
    settings = kwargs.get("settings")
    for setting in settings:
        name = setting.get("name")
        description = setting.get("description")
        on = setting.get("on")
        Setting.objects.get_or_create(name=name, description=description, on=on)