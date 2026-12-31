import voluptuous as vol
from homeassistant import config_entries
from homeassistant.const import CONF_NAME

from .const import CONF_UID, DOMAIN


class BilibiliLiveConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        errors = {}
        existing_entries = self._async_current_entries()

        if user_input is not None:
            uid = user_input[CONF_UID].strip()
            name = user_input[CONF_NAME].strip() or "Bilibili Live"

            if not uid.isdigit():
                errors[CONF_UID] = "invalid_uid"
            else:
                for entry in existing_entries:
                    if str(entry.data.get(CONF_UID, "")).strip() == uid:
                        return self.async_abort(reason="uid_already_configured")

                return self.async_create_entry(
                    title=name,
                    data={CONF_UID: uid, CONF_NAME: name},
                )

        schema = vol.Schema(
            {
                vol.Required(CONF_UID): str,
                vol.Required(CONF_NAME, default="Bilibili Live"): str,
            }
        )
        return self.async_show_form(
            step_id="user",
            data_schema=schema,
            errors=errors,
            description_placeholders={
                "existing_uids": ", ".join(
                    str(entry.data.get(CONF_UID, "")) for entry in existing_entries
                )
            },
        )
