from .base import InclusionAdminNode
from django.template import Library
from django.contrib.admin.templatetags.admin_list import result_list 

register = Library()

@register.tag(name="event_result_list")
def event_result_list_tag(parser, token):
    return InclusionAdminNode(
        parser,
        token,
        func=result_list,
        template_name="event/change_list_results.html",
        takes_context=False,
    )

@register.tag(name="change_list_object_tools")
def change_list_object_tools_tag(parser, token):
    """Display the row of change list object tools."""
    return InclusionAdminNode(
        parser,
        token,
        func=lambda context: context,
        template_name="change_list_object_tools.html",
    )
