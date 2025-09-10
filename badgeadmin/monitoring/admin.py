from django.contrib import admin
from .models import DiscordMessage, PageAccess
from django.contrib.auth.models import Group
from django.db.models import Case, When, Value, BooleanField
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
        experiment_group_ids = Group.objects.filter(name__in=["Experiment_High", "Experiment_Low"]).values_list("name", flat=True)
        qs = qs.annotate(in_experiment_group=Case(
            When(id__in=experiment_group_ids, then=Value(True)),
            default=Value(False),
            output_field=BooleanField()
        ))
        return qs



class PageAccessAdmin(admin.ModelAdmin):
    list_display = ["student", "page", "timestamp"]
    search_fields = ["student__user__username"]
    list_filter = ["page"]

admin.site.register(DiscordMessage, DiscordMessageAdmin)
admin.site.register(PageAccess, PageAccessAdmin)