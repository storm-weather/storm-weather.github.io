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
