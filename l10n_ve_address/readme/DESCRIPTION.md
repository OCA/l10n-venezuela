Adds the Venezuelan political-territorial division to contact addresses:

- The 24 Venezuelan states.
- 335 municipalities (`res.country.municipality`) and 1,125 INE parishes
  (`res.country.parish`), preloaded with their INE code in the standard
  *Code* field and their CNE code when available.
- *Municipality* and *Parish* fields on contacts, filtered by the selected
  state and municipality.
- External IDs derived from the INE codes, so they remain stable when the
  territory data is updated.

## Data source

The territory data was retrieved from the official SEGEN/APN API at
<https://apisegen.apn.gob.ve> on 2026-12-06. The API provides the INE and
CNE codes used in this module.

The module code is licensed under AGPL-3. The API documentation does not
declare a specific license for the data; the source and retrieval date are
documented here.
