"""
Tutor plugin: ost2_legacy_course_catalog

Keep the legacy LMS homepage (/) and course-discovery page (/courses) on Verawood.

tutor-mfe 21+ ships a "catalog" MFE (openedx/frontend-app-catalog). When it is in
MFE_APPS, tutor-mfe's openedx-lms-common-settings patch sets
ENABLE_CATALOG_MICROFRONTEND = True, and edx-platform's branding views
(lms/djangoapps/branding/views.py index() and courses()) then 301 both / and
/courses to apps.<host>/catalog/. That skips everything OST2 hangs off the legacy
pages: ost2_courses_hide_completed, ost2_course_discovery_sort, and the
tutor-indigo homepage/courses.html overrides.

Dropping "catalog" from MFE_APPS removes that setting (use_catalog_mfe() falls back
to False) and stops tutor-mfe building and routing the catalog app. On Teak's
tutor-mfe there is no catalog app, so this plugin is a no-op there.

Remove this plugin if OST2 moves to the catalog MFE (port hide-completed and the
ordering into a frontend-app-catalog fork first).

Settings change for the LMS (no openedx rebuild); the mfe image drops the catalog
app on its next build:
    cp ost2_legacy_course_catalog.py "$(tutor plugins printroot)"/
    tutor plugins enable ost2_legacy_course_catalog
    tutor config save
    tutor local restart lms
"""
from tutormfe.hooks import MFE_APPS

__version__ = "1.0.0"


@MFE_APPS.add()
def _ost2_drop_catalog_mfe(apps):
    apps.pop("catalog", None)
    return apps
