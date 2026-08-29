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
