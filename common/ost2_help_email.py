"""
Tutor plugin: ost2_help_email (all boxes: dev, p, beta)

Points every help and support address Open edX shows at help@ost2.fyi
(Xeno, 2026-12-27). Before this they all showed CONTACT_EMAIL, info@ost2.fyi.

Tutor's production.py (Tutor 20 on Teak and 22 on Verawood alike) derives these
settings from CONTACT_EMAIL near the top.
The production-settings patches come after that, so this plugin sets only the
ones Open edX shows as a help or support address:

    CONTACT_EMAIL           activation email ("If you need help ... email"), the
                            contact line in ACE emails, /support/contact_us,
                            certificate help on the legacy dashboard
    DEFAULT_FEEDBACK_EMAIL  learner dashboard MFE support link, disabled-account
                            message
    TECH_SUPPORT_EMAIL      Studio home
    BUGS_EMAIL              Studio's "activation invalid" page
    MFE INFO_EMAIL          authn reset page: "For additional help, contact ..."
    MFE PASSWORD_RESET_SUPPORT_LINK  authn password-reset error messages

The sender addresses Tutor derives from CONTACT_EMAIL (DEFAULT_FROM_EMAIL,
SERVER_EMAIL, NOTIFICATIONS_DEFAULT_FROM_EMAIL, API_ACCESS_FROM_EMAIL) are
computed before these patches and keep info@ost2.fyi, so CONTACT_EMAIL in
config.yml stays info@ost2.fyi too.

Settings-only change, no image rebuild:
    cp ost2_help_email.py "$(tutor plugins printroot)"/
    tutor plugins enable ost2_help_email
    tutor config save
    tutor local restart lms cms lms-worker cms-worker
The MFEs read MFE_CONFIG from the LMS API, which caches it for a few minutes.
"""
from tutor import hooks

__version__ = "1.0.0"

HELP_EMAIL = "help@ost2.fyi"

_SETTINGS = "\n".join(
    f'{name} = "{HELP_EMAIL}"'
    for name in ("CONTACT_EMAIL", "DEFAULT_FEEDBACK_EMAIL", "TECH_SUPPORT_EMAIL", "BUGS_EMAIL")
)

hooks.Filters.ENV_PATCHES.add_items([
    ("openedx-lms-production-settings", _SETTINGS),
    ("openedx-cms-production-settings", _SETTINGS),
    (
        "mfe-lms-production-settings",
        f'MFE_CONFIG["INFO_EMAIL"] = "{HELP_EMAIL}"\n'
        f'MFE_CONFIG["PASSWORD_RESET_SUPPORT_LINK"] = "mailto:{HELP_EMAIL}"',
    ),
])
