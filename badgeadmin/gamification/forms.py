from django import forms
from gamification.widgets import RequirementWidget
from gamification.models import Badge

class QrCodeActivationForm(forms.Form):
    activation_date = forms.DateField(
        label=False,
        required=True,
        widget=forms.DateInput(attrs={
            'type': 'date',
            'class': 'form-control'
        })
    )

    activation_time = forms.TimeField(
        label=False,
        required=True,
        widget=forms.TimeInput(format='%H:%M', attrs={
            'type': 'time',
            'class': 'form-control'
        })
    )


class BadgeForm(forms.ModelForm):
    class Meta:
        model = Badge
        fields = ["badge_name", "badge_points", "badge_description", "badge_ordering", "badge_requirement"]
        widgets = {
            "badge_requirement": RequirementWidget(),  # attach your dynamic UI
        }
