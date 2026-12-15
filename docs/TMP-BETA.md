# TMP beta / Beta TMP

Experimental support for Deco S1900 hardware V1.0, firmware 1.5.2 Build 20240927 Rel. 68997. The local prototype was tested on a three-node mesh; this public adaptation has not yet been tested on HA Core. HTTP remains the default for existing installations.

## Setup (English)

1. Back up Home Assistant. Do not remove the existing config entry.
2. In an environment compatible with HA Core, create a Python virtual environment at `/config/deco_tmp_runtime/venv`. The interpreter and native dependencies must run inside the HA Core container, not merely the SSH add-on. Do not downgrade Core's Paramiko.
3. In that isolated environment install the exact upstream source revision and tested Paramiko version:

       /config/deco_tmp_runtime/venv/bin/python -m pip install 'paramiko==4.0.0' 'pydeco @ https://github.com/mthsg/pydeco/archive/1e187b68befbc0dfc8f30b19fa5e229cc91388f9.zip'

4. Obtain the router's SHA-256 SSH public-key fingerprint (64 hexadecimal digits) from a trusted local connection on TCP 20001; independently verify its identity before trusting the fingerprint. Never expose this port to the internet.
5. In Devices & services, reconfigure the existing integration: master IP, password, TP-Link email and verified fingerprint. Leave both optional TMP fields blank to use HTTP. Do not share credentials or diagnostics publicly without reviewing them.
6. Confirm all sensors and then manually test guest Wi-Fi ON/OFF using both the Deco app and a client scanning for the SSID. Allow time for the radios to apply changes. The switch confirms configuration, not actual radio transmission.
7. For rollback, reconfigure with both TMP fields empty, or restore your backup.

## Installazione (italiano)

Eseguire un backup e conservare la voce di integrazione esistente. Installare il runtime isolato come descritto sopra: deve funzionare dentro HA Core, non solo nel terminale SSH. Non modificare Paramiko di Core. In Riconfigura inserire IP master, password, e-mail TP-Link e impronta SHA-256 verificata. Lasciare entrambi i campi TMP vuoti per tornare a HTTP. Verificare i sensori, l'accensione e lo spegnimento nell'app e la presenza reale dell'SSID. Il comando conferma la configurazione, non l'effettiva trasmissione radio.

## Limitations

- HACS can install the integration files but cannot yet provision the isolated TMP runtime automatically.
- The router uses legacy SSH negotiation. Paramiko 5.1 failed on the tested firmware; do not weaken security globally.
- Concurrent app or web sessions may interfere with authentication; do not retry failed passwords repeatedly.
- No automatic guest activation at startup. No cloud API. No personal QR code included.
- Configuration flow, migration, runtime compatibility, CI and repeated polling need validation before stable release.

## Credits

TMP protocol access uses [pydeco](https://github.com/mthsg/pydeco), MIT, copyright 2026 mthsg. It is installed separately from upstream; this repository does not redistribute its source.
