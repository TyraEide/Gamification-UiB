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
        widget=forms.TimeInput(format='%H:%M', attrs={
            'type': 'time',
            'class': 'form-control'
        })
    )