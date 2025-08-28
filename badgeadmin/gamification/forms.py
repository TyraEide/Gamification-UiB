from django import forms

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
        widget=forms.TimeInput(attrs={
            'type': 'time',
            'class': 'form-control',
            'format': '%H:%M'
        })
    )