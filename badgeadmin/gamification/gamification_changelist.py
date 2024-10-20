from django.contrib.admin.views.main import ChangeList
from django.db.models.base import Model

class GamificationChangeList(ChangeList):
    def url_for_result(self, result: Model) -> str:
        return '/%s/edit' % self.opts.model_name