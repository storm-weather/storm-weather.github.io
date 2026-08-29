# Storm

Storm is a mobile-first Australian weather website built with Nift and vanilla JavaScript. The public website is the product: Nift generates stable location URLs and the static shell, while one shared JavaScript application handles search, live weather views and local UI state.

Storm is currently a private prototype while the appropriate Bureau of Meteorology third-party data arrangement is confirmed.

## Build

Use the supplied/current Nift executable:

```sh
python3 scripts/build_locations.py
nift build
nift status
```

To refresh the full external locality/postcode catalogue on a network-connected machine:

```sh
python3 scripts/build_locations.py --refresh
nift build
```

See `DATA-SOURCES.md` before changing locality or weather sources.

## Checkpoints implemented

- CP1: responsive application shell and light/dark/system design system
- CP2: Nift-style full-screen mobile navigation
- CP3: internal weather contract and fixture-backed adapter boundary
- CP4: deterministic locality/postcode ingestion and static catalogue generation
- CP5: real Nift location pages, state indexes and sitemap
- CP6: shared client-side town/suburb/postcode search
- CP7: high-priority Today weather experience and seven-day summary

The isolated build environment cannot download the external 2026 locality snapshot, so the checked build uses the bundled multi-state seed. The generator is designed to expand to the full catalogue with `--refresh`; do not mistake the seed count for national coverage.

## Current prototype coverage

The checked-in catalogue currently contains more than 16,000 Australian locality/postcode pages generated from the May 2026 postcode snapshot. Search uses a compact derived index and loads it only when needed.

Each location page is a small client-side weather application with Today, 48-hour Forecast, Radar, past-24-hour Observations and Warnings views. The fixture adapter intentionally exercises rainfall amounts, weather icons, observation provenance and warning states before a live Bureau publishing service is connected.

The base visual theme remains neutral grey/charcoal in dark mode; weather state introduces limited semantic colour through sun, rain, storm, warning and temperature treatments.
