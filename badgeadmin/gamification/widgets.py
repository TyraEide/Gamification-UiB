from django import forms
import json
from django.utils.safestring import mark_safe
from gamification.management.config.badge_requirements import BADGE_REQUIREMENT_FORM_FIELDS

# Developed partly using Microsoft CoPilot
class RequirementWidget(forms.Widget):
    template_name = "widgets/badge_requirement_widget.html"

    def get_context(self, name, value, attrs):
        context = super().get_context(name, value, attrs)
    
        context["config_json"] = json.dumps(BADGE_REQUIREMENT_FORM_FIELDS)
        context["value_json"] = json.dumps(value or {})

        return context
    
    
    class Media:
        js = ("admin/js/requirement_editor.js",)
