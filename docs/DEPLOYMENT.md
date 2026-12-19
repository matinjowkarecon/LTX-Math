# Deployment (owner / authorized operator)

This is a publication snapshot, not an instruction to reconfigure the existing @ltxmathbot. Do not use the production bot token, D1 database, or Worker for experiments.

## Prerequisites

- Python 3.12 and Node.js for the offline tests.
- A separate Telegram bot created through BotFather, with inline mode enabled.
- Cloudflare Workers with Python Worker support and a new D1 database.
- An authorized copy of the exact browser bundles from the R4.3.4 release artifacts.
- uv and the Python Workers tooling (pywrangler).

## Reproduce the local release assets

The historical release trees are not embedded in this repository. An authorized owner with LTX-R434-Release.zip or LTX-Public-Repair-Input.zip can recover the exact vendor files:

```sh
python3 tools/restore_vendor.py ~/Downloads/LTX-R434-Release.zip
python3 tools/check.py
```

Every copied path and hash is compared with qa/deployed-assets.sha256. Unexpected files are not extracted. Vendor files are ignored by Git; do not redistribute them without checking the full third-party license inventory.

## Separate Worker setup

1. Copy wrangler.jsonc.example to wrangler.jsonc. Replace the placeholder Worker name, D1 database ID and name, public HTTPS origin (without a trailing slash), and bot username.
2. Supply ALLOWED_USERS as a nonempty comma-separated list of numerical Telegram IDs; the reconstructed public admission policy then accepts any positive integer identity while still requiring signed identity where appropriate. This preserves the historical release's configuration gate. To test safely, use a dedicated development bot; this snapshot has public admission enabled.
3. Supply secrets BOT_TOKEN and OPERATOR_KEY through the platform's secret mechanism. Generate a unique, random operator key of at least 32 characters. Never put either value in source or Git.
4. Configure the Python Worker build using Cloudflare's Python Workers tooling. Example preflight:

   ```sh
   uv run --python 3.12 pywrangler deploy --dry-run --keep-vars
   ```

5. Deploy only the newly configured test service after checking the generated build. Open the new Worker's /operator/setup endpoint and enter the operator key directly in the HTTPS form. Setup checks bot identity, initializes D1, registers the webhook with a derived secret, and checks webhook configuration.
6. Test /health, webhook rejection without authentication, /start, inline results, long visual drafts, Mini App identity, and an actual send in a dedicated Telegram test chat. Verify fresh-user, expiry, dark/light and Persian/English behavior before publishing your own bot. Configure the BotFather menu/commands separately if desired.

The template is a portable example, not a byte-for-byte export of the original deployment configuration. Cloudflare provisioning and real Telegram delivery are not exercised by the offline suite.

## No production changes

GitHub publication neither deploys a Worker nor changes a webhook. CI is offline only. Keep real deployment configuration, receipts, local database, session exports and credentials private.

## Final DocFix publication boundary

The public repository uses portable environment-based origin and bot-identity validation in `src/entry.py`, rather than the production-specific origin and bot name. The final DocFix asset hashes and Telegram UX source correspond to the release receipt; the portable entry point is intentionally not byte-identical to production. Offline tests do not establish live deployment equivalence for that entry point.
