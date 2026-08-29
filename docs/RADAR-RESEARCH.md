# Storm radar reverse-engineering checkpoint

## Decision

Storm no longer uses the legacy per-site radar PNG/FTP loop architecture. The preferred radar architecture is the Bureau of Meteorology current WMTS mapping platform: a normal interactive basemap plus transparent national radar/rain tiles and a local animation timeline.

## BOM findings

- Current BOM web maps expose observed rain as rain rate (mm/h), reflectivity (dBZ), estimated rain over the past hour and accumulated rainfall products.
- Current public WMTS base: `https://api.bom.gov.au/apikey/v1/mapping/timeseries/wmts`.
- Observed rain layers used by Storm:
  - `atm_surf_air_precip_rate_1hr_total_mm_h`
  - `atm_surf_air_precip_reflectivity_dbz`
  - `atm_surf_air_precip_accumulation_1hr_total_mm`
  - `atm_surf_air_precip_accumulation_24hr_total_mm`
- Matrix set: `GoogleMapsCompatible_BoM`, EPSG:3857-derived Australian extent.
- BOM also publishes no-key light/dark basemap tiles through its mapping service.
- Browser clients can generate current timestamps and probe a tiny WMTS tile for publication rollover rather than relying on legacy FTP directory listings.

## Weatherzone findings

Weatherzone's product architecture is an interactive slippy map with precipitation overlays, timeline animation and additional optional layers. Its future-radar product is not merely observed BOM radar: Weatherzone describes it as a prediction derived from past radar and satellite data. Storm should not depend on or imitate private Weatherzone endpoints. The useful design lesson is the map/overlay/timeline model.

## Storm implementation

- Leaflet is loaded lazily only when Radar is opened.
- BOM's own light or dark basemap is selected from Storm's active theme.
- A marker shows the selected locality.
- Rain Rate is the default layer because it answers the practical question of how hard it is raining in mm/h.
- Reflectivity, past-hour accumulation and past-24-hour accumulation are available from the same UI.
- The timeline is built from current timestamps and validates WMTS availability before playback.
- `prefers-reduced-motion` disables automatic playback.

## Publication boundary

This checkpoint proves the browser architecture. Before public promotion, confirm with BOM that Storm's intended public use, attribution, request volume and caching are acceptable under the applicable data-service terms.

## Research references

- BOM radar/map functions: https://www.bom.gov.au/website-help/radar-and-map-functions
- BOM rain radar and weather maps: https://www.bom.gov.au/news-and-media/explore-our-rain-radar-and-weather-maps
- BOM WMTS browser implementation reference (MIT): https://github.com/AshtonAU/bom-radar-card
- Weatherzone Australia radar: https://www.weatherzone.com.au/radar
