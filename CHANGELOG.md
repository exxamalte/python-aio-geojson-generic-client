# Changes

## Unreleased
* Removed the `pytz` dependency. `datetime.UTC` is used instead.
* Bump aio_geojson_client to 2026.12.0.
* Type hints: `_extract_from_feed` accepts a `Feature` or `FeatureCollection`, and `_new_entry` takes `feature: Feature` and `global_data: dict | None`, as in the parent library. mypy passes for the library.
* Added mypy to the CI lint job and to the pre-commit hooks. The CI lint job also runs ruff.
* Code quality: suppressed the `PLR0917` (too many positional arguments) warning on `GenericFeedManager.__init__`, whose signature is kept for compatibility.
* Code quality: tests import `UTC` and `datetime` directly from the `datetime` module (`ICN001`).
* Tests no longer use the deprecated `loop` argument of `ClientSession`. A coverage gate of 95% is enforced in `.coveragerc`.
* Fixed the update failing with an uncaught `ValueError` when a feature has a `pubDate` in an unexpected format. The malformed date is logged and the entry's `publication_date` is `None`.
* README updated: status codes (`OK_NO_DATA` for HTTP 304, `ERROR` for non-GeoJSON responses), a geometry note, and the example uses `asyncio.run()` instead of the deprecated `asyncio.get_event_loop()`.

## 2026.6.0 (30/06/2026)
* Added Python 3.13 support.
* Added Python 3.14 support.
* Removed Python 3.9 support.
* Removed Python 3.10 support.
* Bump aio_geojson_client to 2026.6.0
* Bump geojson to 3.3.0
* Bump pytz to 2026.2
* Bump ruff to 0.15.20
* Code quality improvements
* Changing to date-based versioning

## 0.5 (06/10/2024)
* Bump aio_geojson_client to 0.21.
* Bump geojson to 3.1.0.
  This lifts a restriction that was necessary due to a conflicting Home Assistant integration's dependency.
* Removed Python 3.8 support.
* Code quality improvements.

## 0.4 (11/01/2024)
* Bumped version of upstream aio_geojson_client library to 0.20.
* Improved JSON parsing error handling, especially when not using Python's built-in JSON parsing library.
* Code quality improvements.
* Added Python 3.12 support.
* Bumped library versions: black, flake8, isort.
* Migrated to pytest.

## 0.3 (30/01/2023)
* Restrict geojson dependency to smaller than version 3, to avoid a conflicting 
  dependency with pyowm in Home Assistant.

## 0.2 (30/01/2023)
* Added Python 3.11 support.
* Removed deprecated asynctest dependency.
* Small code quality enhancements.
* Bumped version of upstream aio_geojson_client library to 0.18.
* Bumped dependencies: geojson.

## 0.1 (14/03/2022)
* Initial release with support for generic GeoJSON feeds.
* Calculating distance to home coordinates.
* Support for filtering by distance for all feeds.
* Supporting all the features available in non-async library 
  ([python-geojson-client](https://github.com/exxamalte/python-geojson-client)).
