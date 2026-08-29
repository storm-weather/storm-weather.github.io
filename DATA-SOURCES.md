# Storm data sources

Storm is currently a private prototype. Keep locality catalogue data separate from weather data.

## Locality and postcode catalogue

The generator supports the 2026-05-27 `schappim/australian-postcodes` snapshot as a development catalogue. It contains postcode/locality records across all Australian states and territories. Run:

```sh
python3 scripts/build_locations.py --refresh
```

from a network-connected development environment to refresh `data/australian-postcodes-2026-05-27.csv`, then regenerate the Nift page catalogue.

When the snapshot is unavailable (including this isolated build environment), the generator uses `data/locations.seed.json` so the complete application can still be built and tested. Do not describe that seed as the complete Australian locality list.

Before public launch, review and pin a locality source with explicit redistribution terms, and reconcile it with the stable identifiers/data products BOM recommends for third-party publishers.

## Bureau of Meteorology

BOM weather products are intentionally isolated behind the JavaScript adapter in `content/assets/js/script.js`. The prototype uses deterministic local fixture data. Do not scrape the BOM consumer website or commit private endpoints/credentials.

Before publication, confirm the appropriate Registered User Service/data licence, permitted endpoints, attribution, warnings handling, caching and browser/CORS requirements with BOM.

## Australia overview map

Storm's national overview outline is derived from the Natural Earth low-resolution Australia geometry. Natural Earth map data is public domain. The current SVG path is projected into Storm's 760 x 560 view box without using a runtime mapping library.

Capital markers use WGS84 latitude/longitude coordinates and are projected by `projectAustralia()` in the shared browser application. They are not hand-positioned against the artwork. This keeps Perth, Darwin, Adelaide, Melbourne, Hobart, Canberra, Sydney and Brisbane geographically consistent if the map presentation changes.

## Prototype live radar and warnings

Storm's Radar view may load the Bureau's current 128 km radar GIF for a configured nearby radar site and links to the matching Bureau product page. The Bureau documents individual radar images as five-minute products and publishes radar product/site catalogues.

Storm's Warnings view attempts to read the Bureau's state/territory land-warning XML/RSS feed in the browser. If cross-origin browser access prevents parsing it, Storm falls back to a direct link to the official feed. The Bureau explicitly says RSS warnings are an alternate access mechanism and not the sole source during warning events.

These integrations are for private prototype evaluation until Storm has confirmed the appropriate Bureau publishing/registered-user licence and attribution arrangement. Do not treat the current anonymous/RSS access as publication approval.
