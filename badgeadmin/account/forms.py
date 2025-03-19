from django import forms
from allauth.account.forms import SignupForm

class DiscordUsernameForm(forms.Form):
    discord_username = forms.CharField(
        label=False,
        max_length=32,
        required=True,
        widget=forms.TextInput(
            attrs={
                "placeholder": "Discord Username", 
                "autocomplete": "discord username"}
        ),
    )

class DiscordAndFeideUsernameForm(DiscordUsernameForm):
    feide_username = forms.CharField(
        label=False,
        max_length=32,
        required=True,
        widget=forms.TextInput(
            attrs={
                "placeholder": "Feide Username", 
                "autocomplete": "discord username"}
        ),
    )