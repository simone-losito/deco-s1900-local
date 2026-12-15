# Changelog

## 1.1.0-beta.3 (development)

- Align isolated package loading with the locally tested architecture using HA Core's interpreter in a separate process.
- Include an explicit provisioning CLI and dependency import self-test; existing runtime files are not overwritten.
- Add offline worker tests and CI compilation/JSON validation on Python 3.12–3.14.
- Improve authentication/timeout errors and remove node names and raw endpoint errors from diagnostics.
- Pending: HA Core runtime verification, reconfiguration and real device tests; not a stable release.


## 1.1.0-beta.2 (development)

- Correct guest Wi-Fi state detection, including mixed bands.
- Optional isolated TMP backend and native guest switch.
- Preserve HTTP default and existing config entries.
- Add optional email and verified router fingerprint to configuration.
- Redact TMP credentials in diagnostics.
- Document isolated runtime and upstream MIT dependency; add regression tests.
- Pending: HA Core/HACS validation and hardware tests of the public adaptation.


## 1.0.1

- Fixed HACS and Hassfest review issues for the 1.0.1 release preparation
- Fixed manifest and integration version consistency
- Fixed mesh topology formatting to emit real newlines
- Removed the pre-filled private LAN address from the config flow
- Masked password fields in setup, reauthentication, and reconfiguration flows
- Reduced sensor attributes to compact summaries and removed detailed client lists from persistent state attributes
- Fixed Buy Me a Coffee links

## 1.0.0

- Fixed the options flow that caused a 500 error from the integration gear icon
- Added automatic reload after changing options
- Added reauthentication and reconfiguration flows
- Added diagnostics with sensitive-data redaction
- Added system health information
- Added HACS repository structure
- Added HACS and Hassfest validation workflows
- Added local brand assets
- Added Italian and English translations
- Added project metadata for Simone Losito
- Added optional Buy Me a Coffee support link
