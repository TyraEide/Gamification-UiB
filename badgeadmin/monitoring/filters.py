from django.contrib.admin import SimpleListFilter, BooleanFieldListFilter


class InExperimentGroupFilter(SimpleListFilter):
    title = "experiment group"
    parameter_name = "in_experiment_group"

    def lookups(self, request, model_admin):
        return (
            ("yes", "Yes"),
            ("no", "No"),
        )
    
    def queryset(self, request, queryset):
        value = self.value()
        if value == "yes":
            return queryset.filter(in_experiment_group=True)
        elif value == "no":
            return queryset.filter(in_experiment_group=False)
        return queryset