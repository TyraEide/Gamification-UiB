from django.template import Library
from django.conf import settings

register = Library()

@register.simple_tag()
def get_logo(provider):
    logo_url = provider.app.settings["logo"]
    return logo_url