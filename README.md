# Southern Saudi Attacks Tracker

Houthi missile and drone attacks on Jazan, Najran and Asir, 2026 · مرصد الهجمات على جنوب المملكة

**Live map:** https://abutaleb012.github.io/southern-saudi-geoint/  
**Arabic version (النسخة العربية):** https://abutaleb012.github.io/southern-saudi-geoint/ar.html  
**Phone map (iPhone and Android):** https://abutaleb012.github.io/southern-saudi-geoint/map.html (Arabic: add `?lang=ar`)

Ali Abutaleb, PhD

This is an open-source GEOINT baseline for Jazan, Najran and Asir, the three Saudi regions on the Yemen border, covering the months since the Houthis resumed missile and drone attacks on Saudi Arabia in July 2026. It looks only at civilians: who lives near the border, and what the attacks have done to them. It does not analyze military targets, launch sites or trajectories.

## What the page shows

About 364,000 people live within 10 km of the Saudi-Yemen border and about 1,000,800 within 25 km, based on WorldPop's 2026 population model. The map shows residents per km² and the 0-10 km and 10-25 km bands.

The incident register lists 22 attacks with civilian impact between 13 July and 8 December 2026, with 3 deaths and 143 injuries as stated by Saudi authorities. Six Houthi claims that Saudi Arabia did not confirm are kept in a separate layer and are not counted.

On the map you can drag a timeline to choose dates, click an incident in the list to zoom to it, and read each event's sources. Symbols show the type of event (direct hit, interception debris, attack repelled) and how well it is sourced (an official statement plus independent evidence, an official statement only, or an unconfirmed claim).

For each region, the page gives ACLED's 2026 remote strikes per million residents and reported injuries per 100,000 residents.

## Data in this repository

| File | Contents |
|---|---|
| `data/southern_saudi_incident_register_2026_v0.6.csv` | Incident register with sources, casualties, damage and location precision |
| `data/houthi_claims_unconfirmed_2026.csv` | Houthi claims not confirmed by Saudi authorities |
| `data/incidents_2026_v0.6.geojson` | Incidents as points, with multi-city events as multipoints |
| `data/southern_saudi_geoint_2026.gpkg` | All layers in one GeoPackage: regions, incidents, claims, border bands, border line |
| `data/border_bands.geojson`, `data/border_line.geojson` | The 0-10 km and 10-25 km bands inside Saudi Arabia, and the border line |
| `data/border_exposure_2026.csv` | Residents by distance band and region |
| `data/residents_per_km2_2026_330m.tif` | Residents per km² in cells of about 330 m, EPSG:4326 |
| `data/exposure.py` | Script that produced the border exposure figures |

## Method and limits

Casualty and damage figures come from Saudi authorities: Civil Defense, the coalition spokesman, the Energy Ministry and the civil aviation authority. They were cross-checked against Reuters, AP, AFP, Anadolu and Al Jazeera reporting but have not been verified independently.

Locations are approximate. Multi-city events appear at each city or airport they name, and one incident (Al-Tuwal, 12 September) has no location at all.

WorldPop counts are a model projection, not a census. The border bands are measured from the generalized Natural Earth boundary, so band edges are accurate to about 1 km.

ACLED figures are 2026 totals per region. ACLED's fatality counts include non-civilians, so they are not used.

## Sources and licenses

- Conflict counts: Armed Conflict Location & Event Data (ACLED), [acleddata.com](https://acleddata.com). ACLED's terms of use apply.
- Population: WorldPop R2025A, CC BY 4.0.
- Region boundaries: Overture Maps and OpenStreetMap, ODbL 1.0.
- Coastlines and country outlines: Natural Earth, public domain.
- Map library: Leaflet.
