from allauth.account.forms import SignupForm
from django import forms
from django.utils.translation import gettext_lazy as _

class GamificationSignupForm(SignupForm):
    discord_username = forms.CharField(
        max_length=32, 
        label=_('Discord Username'),
        required=True,
        widget=forms.TextInput(
            attrs={
                "placeholder": _("Discord Username"), 
                "autocomplete": "username"
                }
        ),
    )

    def __init__(self, *args, **kwargs):
        self.sociallogin = kwargs.pop('sociallogin', None)
        super(GamificationSignupForm, self).__init__(*args, **kwargs)
        del self.fields['username']
        del self.fields['email']
        del self.fields['password1']
        del self.fields['password2']
    
    