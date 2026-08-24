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

Hallwarden currently supports one configured instance. This matches its global service
contract and keeps existing service calls unambiguous. Existing configured entries retain
their `api_url` and `api_token` unchanged.

## Compatibility note

`hallwarden-household-1` remains the API instance identifier and the namespace for
existing Home Assistant entity unique IDs. Replacing it independently in Hallwarden would
cause entity churn for installations that upgrade Hallwarden before this integration, so no
identifier migration is performed.

## Development Checks

```sh
python -m ruff check custom_components tests
python -m pytest
```
