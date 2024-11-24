from django import template


register = template.Library()

@register.filter
def app_urlname(value, arg):
    return "%s:%s" % (value.model_name, arg)