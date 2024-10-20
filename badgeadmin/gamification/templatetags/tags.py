from django.template import Library
from django.utils.dateparse import parse_datetime

register = Library()

@register.filter
def format_time(datetime):
    return parse_datetime(datetime)