from allauth.socialaccount.adapter import DefaultSocialAccountAdapter
from ..models import Student, StudentID
from django.urls import reverse
from django.shortcuts import redirect
from django.contrib.auth import get_user_model
from django.utils.translation import gettext_lazy as _
from allauth.core.exceptions import ImmediateHttpResponse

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
                student_id = StudentID.objects.get(sid=userid_feide)
                Student.objects.create(student_id=student_id, student_discord_username='', student_total_points=0)
                return super().save_user(request, sociallogin, form)
        raise ImmediateHttpResponse(redirect(reverse('access_denied')))
    
