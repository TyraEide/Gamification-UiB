from allauth.socialaccount.adapter import DefaultSocialAccountAdapter
from allauth.account.adapter import DefaultAccountAdapter
from ..models import StudentID
from django.urls import reverse
from django.shortcuts import redirect
from django.contrib.auth import get_user_model
from django.utils.translation import gettext_lazy as _
from allauth.core.exceptions import ImmediateHttpResponse
from django.contrib.auth.models import Group

User = get_user_model()

class GamificationSocialAccountAdapter(DefaultSocialAccountAdapter):
    
    def save_user(self, request, sociallogin, form=None):
        """
        Saves a newly signed up social login if the eduPersonPrincipalName exists as a StudentID object in the database. 
        """
        # Check if userid_feide is in list of StudentIDs
        userid_feide = sociallogin.account.extra_data['https://n.feide.no/claims/eduPersonPrincipalName'].split('@')[0]
        if userid_feide:
            if StudentID.objects.filter(sid=userid_feide).exists():
                user = super().save_user(request, sociallogin, form)
                group, created = Group.objects.get_or_create(name="NoDiscord")
                user.groups.add(group)
                return user
        raise ImmediateHttpResponse(redirect(reverse('access_denied')))
    
    def is_open_for_signup(self, request, sociallogin):
        return True
    
class GamificationAccountAdapter(DefaultAccountAdapter):
    
    def is_open_for_signup(self, request):
        return False

