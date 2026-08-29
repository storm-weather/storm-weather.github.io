# Storm weather contract

Storm pages and UI components consume Storm's own data model. They must not depend on BOM-specific field names or URLs.

## Location

- `id`: stable Storm identifier
- `name`: display name
- `state`: ACT/NSW/NT/QLD/SA/TAS/VIC/WA
- `postcode`: four-character postcode when present
- `lat`, `lon`: optional catalogue coordinates
- `url`: canonical Storm location page
- future weather mapping identifiers are adapter-owned

A location is not an observation station. Forecast location and current-observation provenance must remain independently identifiable.

## CurrentConditions

- temperature
- apparent/feels-like temperature
- condition summary
- humidity
- wind direction/speed/gust where available
- rainfall since 9am where available
- observation timestamp
- observation station/source identity

## HourlyForecast

- valid local time
- temperature
- rain probability/amount
- condition
- wind
- humidity
- UV where provided

## DailyForecast

- local date
- min/max temperature
- condition/precis
- rain probability and possible amount
- UV/fire-danger details where appropriate

## Warning

Warnings are safety information. The adapter must preserve source identity, product identifier, issued/updated/expiry times, affected region and exact warning content where source terms require verbatim reproduction.

## Adapter rules

1. Network transport belongs in the adapter.
2. BOM product identifiers and schemas stay in the adapter.
3. UI accepts missing fields without inventing values.
4. Fixture data exercises the same UI contract as live data.
5. No credentials may be embedded in browser assets.
6. Live publication remains gated on approved BOM access/licensing.

## Rainfall and history contracts

Storm treats rainfall amount as first-class information rather than only showing probability:

- current/today views expose forecast probability and possible millimetres;
- current conditions may expose rain in the last hour, past 24 hours, and since 9am;
- the detailed forecast presents 48 hourly forecast records;
- observations present the previous 24 hourly records and identify their observation station;
- forecast values and observations must never be presented as if they came from the same physical source.

## Browser application and resilience

Location pages are stable Nift-generated documents, but Today, Forecast, Radar, Observations and Warnings are views of one shared browser application. Hash navigation must preserve browser back/forward behaviour without full document reloads.

The large national search catalogue is lazy-loaded only when location search needs it. A failure to load search data must not prevent a known location page from rendering its weather view. `location-search.json` is a compact search-only derivative of the full build-time catalogue.

Radar currently uses explicit fixture frames to exercise playback, scrubbing and range-control UI. It must remain labelled as prototype data until a permitted live radar product is connected.
