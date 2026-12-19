"""
Tutor plugin: ost2_courses_hide_completed

On the legacy LMS course-discovery page (/courses), hide the courses a signed-in
learner has already completed (a downloadable certificate), and drop the
org / modes / language facets (meaningless for OST2: one org, one language, and
real courses are all "honor"). When the learner UN-checks the "Not completed"
checkbox (see the courses.html theme override), it sets an `ost2_show_completed`
cookie that re-includes completed courses (a show_completed POST/GET param is
also honoured as a fallback).

The exclusion is applied at QUERY time via the Meilisearch engine's
exclude_dictionary on the course id (which the engine maps to a `NOT _pk = ...`
filter), so result counts and pagination stay correct. The engine takes no
request, so the current learner is found via crum.

IMPLEMENTATION NOTES
  * tutor renders ENV_PATCHES through Jinja, so this settings code contains NO
    "{" / "}" literals -- dicts are built with dict()/subscript assignment.
  * The monkeypatch is installed lazily on the first request (one-shot
    request_started signal) so Django's app registry is fully populated before
    `search.api` / `search.views` are imported -- importing them at settings
    evaluation time would race app loading.
  * It wraps the upstream `MeilisearchEngine.search` and only adds to
    exclude_dictionary for the discovery (course_info) index, which only
    `search.api.course_discovery_search` queries. Everything else, including
    edx-search 5's sort_by and is_multivalue arguments (Verawood's search view
    passes both), goes through to upstream unchanged.
"""
from tutor import hooks

_SETTINGS = '''
# OST2: drop the (meaningless) org / modes / language facets on /courses
COURSE_DISCOVERY_FILTERS = []

# OST2: hide a signed-in learner's completed AND currently-enrolled courses from /courses discovery,
# installed after app-loading via a one-shot request_started signal.
def _ost2_install_hide_completed_courses(sender=None, **kwargs):
    from django.core.signals import request_started
    request_started.disconnect(_ost2_install_hide_completed_courses)

    from django.conf import settings as _settings
    import search.meilisearch as _meili
    from crum import get_current_request

    # OST2: the course-discovery (course_info) index does NOT ship with the
    # primary key (_pk) as a filterable attribute, so a per-course exclusion by id
    # raises "Attribute `_pk` is not filterable". Add it to INDEX_FILTERABLES so a
    # full index (re)build keeps it filterable. An existing index is updated in
    # place by the init task below.
    _course_info_index = getattr(_settings, "COURSEWARE_INFO_INDEX_NAME", "course_info")
    _filterables = _meili.INDEX_FILTERABLES.setdefault(_course_info_index, [])
    if _meili.PRIMARY_KEY_FIELD_NAME not in _filterables:
        _filterables.append(_meili.PRIMARY_KEY_FIELD_NAME)

    # NOTE: discovery result ORDERING (start date, then title) is handled by the
    # separate ost2_course_discovery_sort plugin (RGG_COURSE_DISCOVERY_SORT). This
    # plugin only handles the completed-course EXCLUSION; the two compose (each wraps
    # whatever MeilisearchEngine.search is in place when it installs).

    def _completed_course_ids(user):
        from lms.djangoapps.certificates.models import GeneratedCertificate
        from common.djangoapps.student.models import CourseEnrollment
        rows = GeneratedCertificate.objects.filter(
            user=user, status="downloadable"
        ).values_list("course_id", flat=True)
        enrolled = CourseEnrollment.objects.filter(
            user=user, is_active=True
        ).values_list("course_id", flat=True)
        return sorted(set(str(cid) for cid in list(rows) + list(enrolled)))

    upstream_search = _meili.MeilisearchEngine.search

    def search(self, *args, **kwargs):
        # OST2: exclude this learner's completed courses unless they asked to show them.
        # The "Not completed" checkbox on /courses sets the ost2_show_completed cookie
        # (and we also accept a show_completed POST/GET param as a fallback).
        req = get_current_request() if self.index_name == _course_info_index else None
        user = getattr(req, "user", None) if req is not None else None
        if user is not None and user.is_authenticated:
            show = str(
                req.COOKIES.get("ost2_show_completed", "")
                or req.POST.get("show_completed", "")
                or req.GET.get("show_completed", "")
            ).strip().lower()
            if show not in ("1", "true", "yes", "on"):
                completed = _completed_course_ids(user)
                if completed:
                    exclude_dictionary = dict(kwargs.get("exclude_dictionary") or dict())
                    existing = exclude_dictionary.get("id") or []
                    if not isinstance(existing, list):
                        existing = [existing]
                    exclude_dictionary["id"] = existing + completed
                    kwargs["exclude_dictionary"] = exclude_dictionary
        return upstream_search(self, *args, **kwargs)

    _meili.MeilisearchEngine.search = search

from django.core.signals import request_started as _ost2_request_started
_ost2_request_started.connect(_ost2_install_hide_completed_courses)
'''

hooks.Filters.ENV_PATCHES.add_item(
    ("openedx-lms-common-settings", _SETTINGS)
)

# Make _pk filterable on the existing course_info index (idempotent), so the exclusion
# works without a course reindex (launch with OPENEDX_INIT_REINDEX_COURSES=false skips it).
# No `{` characters (avoids Jinja templating of the init-task string).
_INIT_TASK = r"""
echo "ost2_courses_hide_completed: ensuring course_info._pk is filterable"
./manage.py lms shell <<'PYEOF'
import search.meilisearch as ms
from django.conf import settings
idx = getattr(settings, "COURSEWARE_INFO_INDEX_NAME", "course_info")
client = ms.get_meilisearch_client()
index = client.get_index(ms.get_meilisearch_index_name(idx))
ms.update_index_filterables(client, index, [ms.PRIMARY_KEY_FIELD_NAME])
print("ost2_courses_hide_completed: filterableAttributes ->", sorted(index.get_filterable_attributes()))
PYEOF
"""

hooks.Filters.CLI_DO_INIT_TASKS.add_item(("lms", _INIT_TASK))
