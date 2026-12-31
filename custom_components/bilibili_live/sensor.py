from datetime import datetime
import logging

import requests
import voluptuous as vol
from homeassistant.components.sensor import PLATFORM_SCHEMA
from homeassistant.const import CONF_NAME
import homeassistant.helpers.config_validation as cv
from homeassistant.helpers.entity import Entity

from .const import CONF_UID, DOMAIN

_LOGGER = logging.getLogger(__name__)

API_URL = "https://api.live.bilibili.com/room/v1/Room/get_status_info_by_uids"
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/131.0.0.0 Safari/537.36"
    ),
    "Referer": "https://live.bilibili.com/",
    "Content-Type": "application/json",
}

PLATFORM_SCHEMA = PLATFORM_SCHEMA.extend(
    {
        vol.Required(CONF_UID): cv.string,
        vol.Optional(CONF_NAME): cv.string,
    }
)


async def async_setup_entry(hass, config_entry, async_add_entities):
    uid = str(config_entry.data[CONF_UID]).strip()
    custom_name = config_entry.data.get(CONF_NAME)
    sensor = BilibiliLiveSensor(uid, custom_name)
    await hass.async_add_executor_job(sensor.update)
    async_add_entities([sensor], False)


class BilibiliLiveSensor(Entity):
    def __init__(self, uid, custom_name=None):
        self._uid = str(uid).strip()
        self._attributes = {}
        self._custom_name = custom_name

    @property
    def unique_id(self):
        return f"{DOMAIN}_{self._uid}"

    @property
    def name(self):
        if not self._custom_name or self._custom_name == "Bilibili Live":
            return self._attributes.get("name") or f"{DOMAIN}_{self._uid}"
        return self._custom_name

    @property
    def state(self):
        return self._attributes.get("status")

    @property
    def extra_state_attributes(self):
        return self._attributes

    @property
    def icon(self):
        return "mdi:television-classic"

    def update(self):
        try:
            uid_int = int(self._uid)
        except ValueError:
            _LOGGER.warning("bilibili_live: invalid uid %s", self._uid)
            return

        try:
            resp = requests.post(
                API_URL,
                json={"uids": [uid_int]},
                headers=HEADERS,
                timeout=10,
            )
            resp.raise_for_status()
            payload = resp.json()
            if payload.get("code") != 0:
                _LOGGER.warning(
                    "bilibili_live: API returned code %s (%s) for uid %s",
                    payload.get("code"),
                    payload.get("message") or payload.get("msg"),
                    self._uid,
                )
                return

            info = (payload.get("data") or {}).get(self._uid)
            if not info:
                _LOGGER.warning(
                    "bilibili_live: no room info returned for uid %s", self._uid
                )
                return

            live_status = info.get("live_status", 0)
            status = "直播中" if live_status == 1 else "休息中"
            room_id = info.get("room_id")
            live_ts = info.get("live_time") or 0
            live_time = (
                datetime.fromtimestamp(live_ts).strftime("%Y-%m-%d %H:%M:%S")
                if live_status == 1 and live_ts > 0
                else ""
            )

            self._attributes = {
                "status": status,
                "live_status": live_status,
                "title": info.get("title", ""),
                "name": info.get("uname", ""),
                "room_id": room_id,
                "area": info.get("area_v2_name") or info.get("area_name") or "",
                "live_time": live_time,
                "face": info.get("face", ""),
                "url": f"https://live.bilibili.com/{room_id}" if room_id else "",
                "cover": info.get("cover_from_user") or info.get("keyframe") or "",
                "keyframe": info.get("keyframe", ""),
            }
        except Exception as err:
            _LOGGER.warning(
                "bilibili_live update failed for uid %s: %s", self._uid, err
            )
