"""Generic GeoJSON feed entry."""

from __future__ import annotations

import calendar
from datetime import UTC, datetime
import logging
from time import strptime
from typing import Any

from aio_geojson_client.feed_entry import FeedEntry
from geojson import Feature

from .consts import ATTR_GUID, ATTR_ID, ATTR_PUB_DATE, ATTR_TITLE

_LOGGER = logging.getLogger(__name__)


class GenericFeedEntry(FeedEntry):
    """Generic GeoJSON feed entry."""

    def __init__(self, home_coordinates: tuple[float, float], feature: Feature):
        """Initialise this service."""
        super().__init__(home_coordinates, feature)

    @staticmethod
    def _has_external_id(value: Any) -> bool:
        """Return True if value is a usable external id candidate."""
        return bool(value) or (
            isinstance(value, (int, float)) and not isinstance(value, bool)
        )

    def _search_in_properties(self, name: str) -> Any:
        """Find an attribute in the feed entry's properties."""
        if properties := self.properties:
            return properties.get(name)
        return None

    @property
    def title(self) -> str | None:
        """Return the title of this entry."""
        title = self._search_in_properties(ATTR_TITLE)
        if title is not None:
            return str(title)
        return None

    @property
    def external_id(self) -> str:
        """Return the external id of this entry."""
        # Find a suitable ID for the provided entry.
        external_id = self._search_in_feature(ATTR_ID)
        if not self._has_external_id(external_id):
            external_id = self._search_in_properties(ATTR_ID)
        if not self._has_external_id(external_id):
            external_id = self._search_in_properties(ATTR_GUID)
        if not self._has_external_id(external_id):
            external_id = self._search_in_properties(ATTR_TITLE)
        if not self._has_external_id(external_id):
            # Use geometry as ID as a fallback.
            external_id = hash(self.coordinates)
        return str(external_id)

    @property
    def publication_date(self) -> datetime | None:
        """Return the publication date of this entry."""
        publication_date = self._search_in_properties(ATTR_PUB_DATE)
        if publication_date:
            # Parse the date. Example: 15/09/2018 9:31:00 AM
            try:
                date_struct = strptime(publication_date, "%d/%m/%Y %I:%M:%S %p")
            except (TypeError, ValueError):
                _LOGGER.warning(
                    "Ignoring malformed publication date: %s", publication_date
                )
                return None
            return datetime.fromtimestamp(calendar.timegm(date_struct), tz=UTC)
        return None

    @property
    def properties(self) -> dict | None:
        """Return all properties found for this entry."""
        if (
            self._feature
            and isinstance(self._feature.properties, dict)
            and self._feature.properties
        ):
            return self._feature.properties
        return None
