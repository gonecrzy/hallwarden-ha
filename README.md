# Hallwarden Home Assistant Integration

Home Assistant custom integration for Hallwarden reminder entities.

## Install With HACS Custom Repository

1. Add this repository as a custom repository in HACS.
2. Select category `Integration`.
3. Download `Hallwarden`.
4. Restart Home Assistant.
5. Add the integration from Settings > Devices & services.

## Manual Install

Copy `custom_components/hallwarden` into your Home Assistant config directory:

```text
<config>/custom_components/hallwarden
```

Restart Home Assistant, then add the integration.

## Configuration

The integration needs:

- Hallwarden API URL, for example `http://hallwarden.local:3000`
- API token configured on the Hallwarden server with `HALLWARDEN_API_TOKEN`

## Development Checks

```sh
python -m ruff check custom_components tests
python -m pytest
```
