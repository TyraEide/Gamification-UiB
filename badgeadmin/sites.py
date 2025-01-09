from typing import Any
from django.contrib.admin import AdminSite
from django.urls import reverse

class GamificationAdminSite(AdminSite):
    app_index_template = "gamification/app_index.html"

    def get_app_list(self, request, app_label=None):
        app_list = super().get_app_list(request, app_label)
        for app in app_list:
            app_name = app["app_label"]
            print(app_name+":app_index")
            app["app_url"] = reverse(f"{app_name}:app_index")
            for model in app['models']:
                if model['admin_url']:
                    model['admin_url'] = request.build_absolute_uri('/' + model['object_name'].lower() + '/')
                if model['add_url']:
                    model['add_url'] = request.build_absolute_uri('/' + model['object_name'].lower() + '/add/')

        return app_list
    
    def has_permission(self, request):
        return request.user.is_active
    
    def each_context(self, request: Any) -> Any:
        context = super().each_context(request)
        context.update({
            'site_header': 'Gamification UiB',
            'site_title': 'Gamification UiB',
        })
        return context

gamification_site = GamificationAdminSite(name='myadmin')
