from django.contrib import admin
from .models import DiscordMessage, PageAccess
from django.contrib.auth.models import Group, User
from django.db.models import Case, When, Value, BooleanField, OuterRef, Exists
from .filters import InExperimentGroupFilter

# Register your models here.
class DiscordMessageAdmin(admin.ModelAdmin):
    list_display = ["student", "in_experiment_group", "timestamp", "character_count", "gave_point"]
    search_fields = ["student__user__username"]
    list_filter = ["gave_point", InExperimentGroupFilter]

    def in_experiment_group(self, obj):
        return obj.in_experiment_group
    in_experiment_group.short_description = "in experiment group"
    in_experiment_group.boolean = True

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        experiment_group_ids = Group.objects.filter(name__in=["Experiment_High", "Experiment_Low"]).values_list("id", flat=True)
        
        user_groups_qs = User.groups.through.objects.filter(
            user_id=OuterRef('student__user_id'),
            group_id__in=experiment_group_ids
        )

        qs = qs.annotate(in_experiment_group=Exists(user_groups_qs))
        return qs



class PageAccessAdmin(admin.ModelAdmin):
    list_display = ["student", "page", "timestamp"]
    search_fields = ["student__user__username"]
    list_filter = ["page"]

admin.site.register(DiscordMessage, DiscordMessageAdmin)
admin.site.register(PageAccess, PageAccessAdmin)