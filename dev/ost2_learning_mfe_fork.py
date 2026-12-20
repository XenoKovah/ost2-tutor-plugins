"""
DEV COPY: pins teak3_6_unenrolled-public-view = teak3_5_timing-feedback-midclass-nudge (as on beta) + one
commit: on a public course, a signed-in learner who is not enrolled gets the read-only public_view, no
completion/position handler calls, and an "enroll" alert above every unit (pairs with edx-platform
teak3_23_unenrolled_public_view). The mid-class Timing Feedback nudge stays OFF here: only beta installs
ost2_timing_feedback_midclass_nudge (its MFE_CONFIG flag).

Point the Learning MFE build at the OST2 fork branch that adds the Timing Feedback
nudge to the certificate boxes (course home alert + progress-tab card) when a learner
submitted some but not all Timing Feedback subsections.

teak3_2_timing-feedback-nudge = upstream openedx/frontend-app-learning release/teak.3
(db0a565, exactly what dev was built from) + one commit. All other OST2 learning
customizations are the tutor-indigo Dockerfile patches applied at build time and are
unaffected. NOTE: teak3_1_hide-completion-tracking-better is a separate branch that was
never deployed on dev; this pin deliberately does not include it.

A new branch name changes the Dockerfile ADD line, so a plain `tutor images build mfe`
re-resolves it; use --no-cache-filter=learning-git when re-deploying the SAME branch name.
"""
from tutormfe.hooks import MFE_APPS

__version__ = "1.0.0"

_REPOSITORY = "https://github.com/XenoKovah/frontend-app-learning.git"
# Verawood: teak3_6_unenrolled-public-view ported onto release/verawood.2.
_VERSION = "verawood_1_port_teak3_stack"


@MFE_APPS.add()
def _ost2_point_learning_at_fork(apps):
    if "learning" in apps:
        apps["learning"] = {
            **apps["learning"],
            "repository": _REPOSITORY,
            "version": _VERSION,
        }
    return apps
