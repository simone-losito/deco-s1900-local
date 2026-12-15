# TMP beta / Beta TMP

Experimental support for Deco S1900 hardware V1.0, firmware 1.5.2 Build 20240927 Rel. 68997. The local prototype was tested on a three-node mesh; this public adaptation has not yet been tested on HA Core. HTTP remains the default for existing installations.

## Setup (English)

1. Back up Home Assistant. Do not remove the existing config entry.
2. Install the integration files from this branch in a test instance. Run the included installer explicitly from a Python environment with pip and compatible OS, architecture and Python minor version (ideally HA Core's own interpreter, in an isolated provisioning environment):

       python3 /config/custom_components/deco_s1900_local/install_tmp.py

   It installs into `/config/deco_tmp_runtime/packages`, not into Core's package environment. It uses Paramiko 4.0.0 and upstream pydeco pinned to revision `1e187b68befbc0dfc8f30b19fa5e229cc91388f9`. Existing package directories are checked but never overwritten. Do not downgrade Core's Paramiko.
3. Run the same script with `--check` using the HA Core interpreter, or validate by configuring TMP and checking the integration logs if shell access to Core is not available. Success in the SSH add-on alone does not establish binary compatibility with Core. If provisioning fails, keep HTTP enabled and do not install dependencies globally.

4. Obtain the router's SHA-256 SSH public-key fingerprint (64 hexadecimal digits) from a trusted local connection on TCP 20001; independently verify its identity before trusting the fingerprint. Never expose this port to the internet.
5. In Devices & services, reconfigure the existing integration: master IP, password, TP-Link email and verified fingerprint. Leave both optional TMP fields blank to use HTTP. Do not share credentials or diagnostics publicly without reviewing them.
6. Confirm all sensors and then manually test guest Wi-Fi ON/OFF using both the Deco app and a client scanning for the SSID. Allow time for the radios to apply changes. The switch confirms configuration, not actual radio transmission.
7. For rollback, reconfigure with both TMP fields empty, or restore your backup.

## Installazione (italiano)

Eseguire un backup e conservare la voce di integrazione esistente. Installare il runtime isolato con `python3 /config/custom_components/deco_s1900_local/install_tmp.py` come descritto sopra. Verificare con `--check` nel Python di HA Core, non solo nel terminale SSH. Non modificare Paramiko di Core. In Riconfigura inserire IP master, password, e-mail TP-Link e impronta SHA-256 verificata. Lasciare entrambi i campi TMP vuoti per tornare a HTTP. Verificare i sensori, l'accensione e lo spegnimento nell'app e la presenza reale dell'SSID. Il comando conferma la configurazione, non l'effettiva trasmissione radio.

## Limitations

- HACS can install the integration files; the included CLI provisions the isolated TMP runtime only when explicitly invoked. Automatic provisioning is not implemented.
- The router uses legacy SSH negotiation. Paramiko 5.1 failed on the tested firmware; do not weaken security globally.
- Concurrent app or web sessions may interfere with authentication; do not retry failed passwords repeatedly.
- No automatic guest activation at startup. No cloud API. No personal QR code included.
- Configuration flow, migration, runtime compatibility, CI and repeated polling need validation before stable release.

## Credits

TMP protocol access uses [pydeco](https://github.com/mthsg/pydeco), MIT, copyright 2026 mthsg. It is installed separately from upstream; this repository does not redistribute its source.

## Release checklist

- Offline compilation and unit tests pass on supported Python versions.
- HACS and Hassfest validation passes for the same final commit.
- Test new HTTP and TMP setup, reconfiguration of an existing entry, and wrong fingerprint/password handling.
- Verify original entity IDs and switch availability after reload and reboot; no writes at startup.
- Confirm ON/OFF in the app and on a real client, main network unchanged, and repeated polling remains stable.
- Verify no personal information in the diff and retain a backup/rollback path.
- Only then merge and create the release; no stable claim while any gate remains unverified.
