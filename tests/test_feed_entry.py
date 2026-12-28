"""Tests for GenericFeedEntry property type casting."""

from datetime import UTC, datetime

from geojson import Feature, Point
import pytest

from aio_geojson_generic_client.feed_entry import GenericFeedEntry

HOME_COORDINATES = (-31.0, 151.0)


@pytest.mark.parametrize(
    ("raw_title", "expected"),
    [
        ("Title 1", "Title 1"),
        ("", ""),
        (123, "123"),
        (0, "0"),
        (12.34, "12.34"),
        (True, "True"),
        (False, "False"),
        (["a", "b"], "['a', 'b']"),
        ({"k": "v"}, "{'k': 'v'}"),
        (None, None),
    ],
)
def test_title_type_casting(raw_title, expected):
    """Test title property casts non-None values to str and preserves None."""
    feature = Feature(
        geometry=Point((149.1234, -37.2345)),
        properties={"title": raw_title},
    )
    entry = GenericFeedEntry(HOME_COORDINATES, feature)
    assert entry.title == expected
    if expected is not None:
        assert isinstance(entry.title, str)


def test_title_missing():
    """Test title returns None when absent from properties."""
    feature = Feature(geometry=Point((149.1234, -37.2345)), properties={})
    entry = GenericFeedEntry(HOME_COORDINATES, feature)
    assert entry.title is None


@pytest.mark.parametrize(
    ("feature_id", "properties", "expected"),
    [
        ("feat-1", {}, "feat-1"),
        (12345, {}, "12345"),
        (0, {}, "0"),
        (0.0, {}, "0.0"),
        (12.5, {}, "12.5"),
        ("", {"id": 456}, "456"),
        (None, {"id": 0}, "0"),
        (None, {"id": 789}, "789"),
        (None, {"id": "", "guid": 9876}, "9876"),
        (None, {"guid": 0}, "0"),
        (None, {"guid": True}, "True"),
        (None, {"title": 42}, "42"),
        (None, {"title": 0}, "0"),
    ],
)
def test_external_id_type_casting(feature_id, properties, expected):
    """Test external_id casts non-string IDs to str across all candidate fields."""
    feature = Feature(
        id=feature_id,
        geometry=Point((149.1234, -37.2345)),
        properties=properties,
    )
    entry = GenericFeedEntry(HOME_COORDINATES, feature)
    assert entry.external_id == expected
    assert isinstance(entry.external_id, str)


@pytest.mark.parametrize(
    "properties",
    [
        {},
        {"id": None, "guid": None, "title": None},
        {"id": "", "guid": "", "title": ""},
        {"id": False, "guid": [], "title": None},
        {"id": {}, "guid": False, "title": ""},
    ],
)
def test_external_id_geometry_hash_fallback_is_str(properties):
    """Test external_id falls back to stringified hash of coordinates."""
    feature = Feature(
        geometry=Point((149.1234, -37.2345)),
        properties=properties,
    )
    entry = GenericFeedEntry(HOME_COORDINATES, feature)
    assert entry.external_id == str(hash((-37.2345, 149.1234)))
    assert isinstance(entry.external_id, str)


@pytest.mark.parametrize("falsy_id", [False, [], {}, "", None])
def test_external_id_falsy_non_zero_falls_back_to_distinct_guids(falsy_id):
    """Test falsy non-zero id values fall back to guid without colliding."""
    feature_a = Feature(
        geometry=Point((149.1234, -37.2345)),
        properties={"id": falsy_id, "guid": "guid-a"},
    )
    feature_b = Feature(
        geometry=Point((149.1234, -37.2345)),
        properties={"id": falsy_id, "guid": "guid-b"},
    )
    entry_a = GenericFeedEntry(HOME_COORDINATES, feature_a)
    entry_b = GenericFeedEntry(HOME_COORDINATES, feature_b)
    assert entry_a.external_id == "guid-a"
    assert entry_b.external_id == "guid-b"
    assert entry_a.external_id != entry_b.external_id


@pytest.mark.parametrize("falsy_title", [False, [], {}, "", None])
def test_external_id_falsy_title_falls_back_to_distinct_coordinates(falsy_title):
    """Test falsy non-zero title values fall back to coordinates hash without colliding."""
    coords_a = (149.1234, -37.2345)
    coords_b = (150.5678, -36.9876)
    entry_a = GenericFeedEntry(
        HOME_COORDINATES,
        Feature(geometry=Point(coords_a), properties={"title": falsy_title}),
    )
    entry_b = GenericFeedEntry(
        HOME_COORDINATES,
        Feature(geometry=Point(coords_b), properties={"title": falsy_title}),
    )
    assert entry_a.external_id == str(hash((-37.2345, 149.1234)))
    assert entry_b.external_id == str(hash((-36.9876, 150.5678)))
    assert entry_a.external_id != entry_b.external_id
    assert isinstance(entry_a.external_id, str)
    assert isinstance(entry_b.external_id, str)


@pytest.mark.parametrize(
    ("raw_pub_date", "expected"),
    [
        ("21/09/2018 6:30:00 AM", datetime(2018, 9, 21, 6, 30, tzinfo=UTC)),
        (None, None),
        ("", None),
        (0, None),
        (False, None),
        (1234567890, None),
        (["21/09/2018 6:30:00 AM"], None),
        ("not-a-date", None),
    ],
)
def test_publication_date_type_safety(raw_pub_date, expected):
    """Test publication_date returns datetime or None for all input types."""
    feature = Feature(
        geometry=Point((149.1234, -37.2345)),
        properties={"pubDate": raw_pub_date},
    )
    entry = GenericFeedEntry(HOME_COORDINATES, feature)
    assert entry.publication_date == expected


@pytest.mark.parametrize(
    "raw_properties",
    [
        "not-a-dict",
        ["title"],
        ["pubDate"],
        1,
    ],
)
def test_non_dict_properties_safe_across_accessors(raw_properties):
    """Test non-dict feature.properties does not raise in any property accessor."""
    feature = Feature(geometry=Point((149.1234, -37.2345)))
    feature["properties"] = raw_properties
    entry = GenericFeedEntry(HOME_COORDINATES, feature)
    assert entry.properties is None
    assert entry.title is None
    assert entry.publication_date is None
    assert entry.external_id == str(hash((-37.2345, 149.1234)))
    assert isinstance(entry.external_id, str)
