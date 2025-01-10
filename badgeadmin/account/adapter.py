from allauth.socialaccount.adapter import DefaultSocialAccountAdapter
from gamification.models import StudentID
from django.urls import reverse
from django.shortcuts import redirect
from django.contrib.auth import get_user_model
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
                group = Group.objects.get(name="NoDiscord")
                user.groups.add(group)
                return user
        raise ImmediateHttpResponse(redirect(reverse('access_denied')))
    # TODO: save users for group leaders and teachers