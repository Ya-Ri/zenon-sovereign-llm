"""Config flow module required by Home Assistant when a config entry exists.

The integration is configured from YAML; this flow intentionally offers no UI
wizard.  It exists so HA can load the entry during setup.
"""
from __future__ import annotations

from homeassistant import config_entries

from .const import DOMAIN


class VdeskFleetConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Placeholder flow for the YAML-imported vdesk Fleet entry."""

    VERSION = 1
    MINOR_VERSION = 1

    async def async_step_user(self, user_input=None):
        """Do not offer a UI setup path; YAML owns the configuration."""
        return self.async_abort(reason="not_supported")
