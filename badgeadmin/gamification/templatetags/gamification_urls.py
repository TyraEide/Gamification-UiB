from django import template
from django.urls import reverse

register = template.Library()

@register.filter
def gamification_urlname(value, arg):
    return "%s:%s" % (value.app_label, arg)

@register.filter
def gamification_import_urlname(value, arg):
    return "%s:import_%s" % (value.app_label, arg)