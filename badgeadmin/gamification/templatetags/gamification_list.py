from .base import InclusionAdminNode
from django.template import Library
from django.contrib.admin.templatetags.admin_list import result_list, items_for_result, result_headers
from django.utils.safestring import mark_safe
from django.template.loader import get_template


register = Library()

def results(cl, additional_links):
    for res in cl.result_list:
        rl = list(items_for_result(cl, res, None))
        for event_id in additional_links:
            rl.append(mark_safe(event_id['url_template'] % res.id))
        yield rl

def extended_result_list(cl, additional_links):
    headers = list(result_headers(cl))
    for header in additional_links:
        headers.append(header)

    return {
        'cl': cl,
        'result_headers': headers,
        'results': list(results(cl, additional_links))
    }

@register.inclusion_tag("admin/change_list_results.html", name="event_result_list")
def event_result_list_tag(cl):
    additional_links = (
        {
        'text': 'Register attendance',
        'sortable': False,
        'url_template': '<td><a href="/gamification/event/%s/qr-code/" onclick="setActivationTime(event)" class="button round">Generate qr-code</a></td>'
        },
    )
    return extended_result_list(cl, additional_links)
    

@register.tag(name="change_list_object_tools")
def change_list_object_tools_tag(parser, token):
    """Display the row of change list object tools."""
    return InclusionAdminNode(
        parser,
        token,
        func=lambda context: context,
        template_name="change_list_object_tools.html",
    )

@register.simple_tag
def event_list_filter(cl, spec):
    tpl = get_template("event/filter.html")
    return tpl.render(
        {
            "title": spec.title,
            "choices": list(spec.choices(cl)),
            "spec": spec,
        }
    )