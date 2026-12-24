"""
Tutor plugin: ost2_course_discovery_sort

Sorts the /courses course-discovery catalog (beta.ost2.fyi, Verawood, Meilisearch
backend) by course start date, OLDEST FIRST. Without this, discovery returns
documents in raw insertion order because edx-search's Meilisearch engine passes
no `sort` and the `course_info` index has empty `sortableAttributes`.

Two independent pieces (Piece 1 must be in effect before Piece 2 goes live, or
sorting a non-sortable attribute makes Meilisearch raise invalid_search_sort and
the discovery search 500s):

  Piece 1 -- make `start` sortable on the Meilisearch course_info index.
    Registered as an LMS init task so it re-applies on every
    `tutor local do init` / `launch` (survives an index drop/recreate).
    Idempotent. Changing sortableAttributes does NOT require an edx reindex --
    Meilisearch re-sorts stored docs internally. Apply it immediately once with:
      ~/tutor-venv/bin/tutor local exec -T lms ./manage.py lms shell <<'PY'
      import search.meilisearch as ms
      from django.conf import settings
      idx = getattr(settings, "COURSEWARE_INFO_INDEX_NAME", "course_info")
      c = ms.get_meilisearch_client(); i = c.get_index(ms.get_meilisearch_index_name(idx))
      t = i.update_sortable_attributes(sorted(set(list(i.get_sortable_attributes()) + ["start"])))
      ms.wait_for_task_to_succeed(c, t, timeout_in_ms=30000); print(i.get_sortable_attributes())
      PY

  Piece 2 -- pass `sort_by` on discovery (course_info) queries only, via a
    one-shot request_started wrapper of the upstream MeilisearchEngine.search
    (LMS settings are bind-mounted so no openedx image rebuild -- just
    `tutor config save` + restart lms). It is scoped to self.index_name == the
    discovery index so in-course content search (courseware_content) is
    untouched, and it overrides the start-only sort that edx-search 5 applies
    when the view asks for enable_course_sorting_by_start_date. It also adds the
    sort fields to edx-search's INDEX_SORTABLES, because edx-search 5 resets the
    index's sortableAttributes to that list whenever an engine first touches the
    index (without this, the reset drops content.display_name and every
    discovery search 400s with invalid_search_sort). Celery workers and
    management commands never run that request hook, so a course publish or
    reindex_course still resets the list to ["start"]; the wrapper therefore
    checks the index's sortableAttributes before each discovery search and
    restores them (waiting for the task) when they are missing. Flip
    RGG_COURSE_DISCOVERY_SORT to ["start:desc"] for newest-first, or [] to
    disable.

    Needs edx-search >= 5 (Verawood) for sort_by and search.dataclasses.SortField.

Deploy (LMS-only; course discovery is LMS-served):
    cp ost2_course_discovery_sort.py "$(tutor plugins printroot)"/
    tutor plugins enable ost2_course_discovery_sort
    # apply Piece 1 immediately (see docstring above), THEN:
    tutor config save
    tutor local restart lms lms-worker
"""
from tutor import hooks

__version__ = "2.1.0"

# ---------------------------------------------------------------------------
# Piece 1: ensure `start` is sortable on the discovery index (idempotent).
# No `{` characters (avoids Jinja templating of the init-task string).
# ---------------------------------------------------------------------------
_INIT_TASK = r"""
echo "ost2_course_discovery_sort: ensuring course_info.start is sortable"
./manage.py lms shell <<'PYEOF'
import search.meilisearch as ms
from django.conf import settings
idx = getattr(settings, "COURSEWARE_INFO_INDEX_NAME", "course_info")
client = ms.get_meilisearch_client()
index = client.get_index(ms.get_meilisearch_index_name(idx))
current = list(index.get_sortable_attributes())
wanted = ["start", "content.display_name"]
missing = [a for a in wanted if a not in current]
if missing:
    new = sorted(set(current + wanted))
    task = index.update_sortable_attributes(new)
    ms.wait_for_task_to_succeed(client, task, timeout_in_ms=30000)
    print("ost2_course_discovery_sort: set sortableAttributes ->", new)
else:
    print("ost2_course_discovery_sort: start + title already sortable")
PYEOF
"""

hooks.Filters.CLI_DO_INIT_TASKS.add_item(("lms", _INIT_TASK))

# ---------------------------------------------------------------------------
# Piece 2: inject the sort into discovery queries (course_info index only).
# Appended to LMS+CMS common settings (rendered + bind-mounted). No `{` dict
# literals -> no Jinja conflict. The one-shot receiver defers
# `import search.meilisearch` until the first request, when settings are fully
# configured.
# ---------------------------------------------------------------------------
_SETTINGS_PATCH = '''
# OST2: sort the /courses discovery catalog by course start date (oldest first),
# then alphabetically by course title (content.display_name) as the tie-break for
# courses sharing a start date. Flip the first term to ["start:desc"] for
# newest-first, or set [] to disable. Both fields must be sortable (Piece 1).
RGG_COURSE_DISCOVERY_SORT = ["start:asc", "content.display_name:asc"]

from django.core.signals import request_started as _ost2_request_started


def _ost2_install_discovery_sort_patch(sender=None, **_kwargs):
    _ost2_request_started.disconnect(_ost2_install_discovery_sort_patch)
    from django.conf import settings as _s
    import search.meilisearch as _ms
    from search.dataclasses import SortField

    discovery_index = getattr(_s, "COURSEWARE_INFO_INDEX_NAME", "course_info")
    sort_spec = list(getattr(_s, "RGG_COURSE_DISCOVERY_SORT", None) or [])
    if not sort_spec:
        return
    sortables = _ms.INDEX_SORTABLES.setdefault(discovery_index, [])
    sort_by = []
    for term in sort_spec:
        name, _sep, order = term.partition(":")
        if name not in sortables:
            sortables.append(name)
        sort_by.append(SortField(name=name, order=order or "asc"))

    upstream_search = _ms.MeilisearchEngine.search

    def search(self, *args, **kwargs):
        if self.index_name == discovery_index:
            # Celery workers and management commands never fire request_started, so
            # their engines reset sortableAttributes to ["start"] (a course publish
            # or reindex_course does it). The reset is an async Meilisearch task and
            # the search does not wait for it, so check, and repair synchronously.
            index = self.meilisearch_index
            current = index.get_sortable_attributes()
            if not set(sortables) <= set(current):
                _ms.wait_for_task_to_succeed(
                    _ms.get_meilisearch_client(),
                    index.update_sortable_attributes(sorted(set(current) | set(sortables))),
                    timeout_in_ms=30000,
                )
            kwargs["sort_by"] = sort_by
        return upstream_search(self, *args, **kwargs)

    _ms.MeilisearchEngine.search = search


_ost2_request_started.connect(_ost2_install_discovery_sort_patch)
'''

hooks.Filters.ENV_PATCHES.add_item(("openedx-common-settings", _SETTINGS_PATCH))
