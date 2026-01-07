from allauth.socialaccount.adapter import DefaultSocialAccountAdapter
from gamification.models import StudentID, StaffID, Student
from django.urls import reverse
from django.shortcuts import redirect
from django.contrib.auth import get_user_model
from allauth.core.exceptions import ImmediateHttpResponse
from django.contrib.auth.models import Group
from django.db import transaction
from settings.models import Setting

User = get_user_model()

class GamificationSocialAccountAdapter(DefaultSocialAccountAdapter):
    
    def save_user(self, request, sociallogin, form=None):
        """
        Saves a newly signed up social login if the eduPersonPrincipalName exists as a StudentID or StaffID object in the database. 
        """
        # Check if userid_feide is in list of StudentIDs
        userid_feide = sociallogin.account.extra_data['https://n.feide.no/claims/eduPersonPrincipalName'].split('@')[0]
        if userid_feide:
            if StudentID.objects.filter(sid=userid_feide).exists():
                with transaction.atomic():
                    user = super().save_user(request, sociallogin, form)
                    name = sociallogin.account.extra_data["email"].split("@")[0].split(".")
                    user.first_name = name[0].capitalize()
                    user.last_name = name[-1].capitalize()
                    user.save()

                    # If discord integration is active, set temporary flag for student to supply their username
                    if (Setting.objects.filter(name="discord").first().on):
                        group = Group.objects.get(name="NoDiscord")
                        user.groups.add(group)
                    
                    group = Group.objects.get(name="Student")
                    user.groups.add(group)
                    student_id = StudentID.objects.get(sid=userid_feide)
                    Student.objects.get_or_create(user=user, student_id=student_id)
                    return user
        
            elif StaffID.objects.filter(sid=userid_feide).exists():
                with transaction.atomic():
                    staff = StaffID.objects.get(sid=userid_feide)
                    user = super().save_user(request, sociallogin, form)
                    name = sociallogin.account.extra_data["email"].split("@")[0].split(".")
                    user.first_name = name[0].capitalize()
                    user.last_name = name[-1].capitalize()
                    user.save()
                    if staff.role.role == "Teacher":
                        group = Group.objects.get(name="Teacher")
                    if staff.role.role == "Ta":
                        group = Group.objects.get(name="Ta")
                    user.groups.add(group)
                    return user
        raise ImmediateHttpResponse(redirect(reverse('access_denied')))