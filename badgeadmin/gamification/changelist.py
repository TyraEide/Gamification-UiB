from django.contrib.admin.views.main import ChangeList
from django.contrib.admin.utils import quote
from django.urls import reverse


class GamificationChangeList(ChangeList):
    def url_for_result(self, result):
        pk = getattr(result, self.pk_attname)
        return reverse(
            "%s:change" % self.opts.app_label,
            kwargs={"model_name": self.opts.model_name, "pk": quote(pk)},
        )
    