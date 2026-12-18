# Architecture and data boundaries

## Components

- cloud-assets/startup.js: lightweight initial composer, recovery buffer and lazy asset loading.
- cloud-assets/app.js: rich editor orchestration, structural formulas, optional raw source, preview, preparation and delivery.
- src/entry.py: Python Worker routes, D1 storage, Telegram transport and authenticated operator setup.
- src/scientific_core/, src/message.py, src/scientific_rich.py: bounded parser, structured scientific document model and local MathML/Telegram payload compilation. The compiler does not execute arbitrary TeX.
- src/security.py: Telegram Web App HMAC, duplicate-field and age checks, positive integer identities.
- src/telegram_ux.py, src/telegram_delivery.py, src/message_lifecycle.py: localized routes, prepared delivery, owner-scoped source reuse and edits.
- src/native_demo.py: bounded interactive examples via Telegram callback buttons. Experimental HTML widgets remain as inactive prototypes; no promise of native HTML widget support is made.

## Data flow

A short inline query is compiled into a Telegram result. Longer or richer content is entered in the Mini App, submitted to the backend for validation and prepared for explicit user selection in Telegram. Temporary random tickets and signed identity checks protect specific transitions. The webhook authenticates Telegram updates with an HMAC-derived secret; duplicate updates are claimed atomically to avoid blindly resending uncertain deliveries.

## Retention and privacy

Drafts, tickets, temporary sources and recorded revisions expire after one hour. Expired records are rejected on lookup; scheduled cleanup removes expired database rows. Per-user limits constrain temporary records. Explicit language, default input method, management preference and first-use marker persist. Fixed-category daily counters contain neither message text nor user identity; webhook update IDs are retained temporarily for deduplication. The editor may retain recovery data in local/session browser storage. Clearing server drafts does not delete already-sent Telegram messages or every locally stored browser draft.

Only addressed updates are processed. This does not imply that Telegram never transmits other updates to a bot; its privacy settings and API rules determine what Telegram delivers. The app does not fetch group history. No third-party AI model is required for mathematical compilation.

## Boundaries

- Inline queries have a 256-character input limit; the composer handles longer drafts, subject to compiler and Telegram payload limits.
- A supported Telegram client is needed for full native-rich-message behavior.
- The parser supports a curated scientific syntax, not arbitrary LaTeX documents or unrestricted TeX execution.
- LTX Math is a math authoring tool, not a general computer algebra or automatic proof system.
