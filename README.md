<div align="center">

<p align="center"><img src="branding/logo-dark.svg" width="144" alt="LTX Math logo" /></p>

# LTX Math

**Write mathematics naturally, right inside Telegram.**

A bilingual scientific-message composer and Telegram bot.

[Try @ltxmathbot](https://t.me/ltxmathbot) · [فارسی](README.fa.md) · [English guide (PDF)](docs/LTX-Math-Guide-EN.pdf) · [راهنمای تصویری (PDF)](docs/LTX-Math-Guide-FA.pdf)

</div>

LTX Math makes mathematical communication as natural as ordinary messaging. Write a quick fraction with an inline query, build equations with a visual keyboard, or compose an extended scientific explanation using LaTeX. Designed for students, teachers, and researchers in mathematics, physics, economics, and related fields.

## Try it in Telegram

1. Open [@ltxmathbot](https://t.me/ltxmathbot) and press **Start**.
2. In any chat, type a query **without sending it as ordinary text**.
3. Select the inline result. For longer messages, open the composer from the bot.

| Query | Intended result |
| --- | --- |
| `@ltxmathbot =1/2` | Fraction ½ |
| `@ltxmathbot =x^2` | Superscript x² |
| `@ltxmathbot =sqrt(x)` | Square root √x |
| `@ltxmathbot The answer is $x^2$.` | Prose with inline mathematics |

You do not need to know LaTeX or purchase Telegram Premium to use the bot. Telegram client support for native rich messages and Mini Apps may vary.

## Features

- **Quick inline input:** compact mathematical expressions and prose.
- **Visual composer:** structural formula editing, fractions, powers, roots, matrices, searchable symbol catalog and a dedicated keyboard.
- **Optional LaTeX:** raw source editing, local preview, inline and displayed formulas.
- **Scientific documents:** structured headings, tables, proofs and mathematical blocks.
- **Bilingual experience:** Persian and English, including right-to-left layout and light/dark themes.
- **Message workflow:** prepare, send, reuse, duplicate or edit eligible messages; control source retention.
- **Interactive examples:** fraction, matrix, quadratic value table and step-by-step equation demonstration using native Telegram buttons.

## Architecture

```mermaid
flowchart LR
    U[Telegram user] -->|Inline or private request| T[Telegram Bot API]
    U -->|Visual / LaTeX| M[Telegram Mini App]
    T -->|Authenticated webhook| W[Python Worker]
    M -->|Ticket / signed identity| W
    W --> C[Scientific compiler]
    W --> D[(Cloudflare D1)]
    C -->|Validated rich payload| W
    W -->|Prepared result / rich message| T
```

The composer runs in the browser. The Python backend validates inputs and creates structured scientific payloads; Cloudflare D1 holds bounded temporary state and preferences.

| Path | Purpose |
| --- | --- |
| [src/](src/) | Worker transport, mathematical compiler, identity, delivery and lifecycle |
| [cloud-assets/](cloud-assets/) | First-party editor, styles, catalog and startup code |
| [tests/](tests/) | Offline Python route, compiler, delivery and security tests |
| [qa/](qa/) | Regression contracts and catalog/asset fixtures |
| [docs/](docs/) | User guides, architecture and deployment notes |
| [tools/](tools/) | Local QA and verified vendor restoration |

## Documentation

- [Installation and deployment](docs/DEPLOYMENT.md)
- [Technical architecture and privacy](docs/ARCHITECTURE.md)
- [Validation and release scope](docs/VALIDATION.md)
- [Reporting bugs](CONTRIBUTING.md) · [Security reporting](SECURITY.md)
- [Release history](CHANGELOG.md)

## Local verification

From the repository root, with Python 3.12+ and Node.js:

```sh
python3 tools/check.py
```

Tests use synthetic requests and an in-memory SQLite stand-in for D1. No Telegram account, token or cloud deployment is required. GitHub Actions runs the same offline checks.

## Project status

**R4.3.4 — first public product release, December 2026.** The separately hosted bot remains independent of GitHub. See the [validation record](docs/VALIDATION.md) for what has and has not been verified.

Versioned third-party browser bundles are not redistributed in this source publication: the release export did not include complete upstream notices and lockfiles. The owner can restore the exact assets from the original release archive for personal deployment using [the restoration tool](docs/DEPLOYMENT.md). A bare clone is sufficient for offline tests, not for launching the full visual composer.

## Rights & credits

Project by **Matin**, 2026. First-party source available for inspection; **all rights reserved**. No open-source license is granted. See [COPYRIGHT.md](COPYRIGHT.md) and [THIRD_PARTY.md](THIRD_PARTY.md).

LTX Math is an independent project and is not affiliated with Telegram or Cloudflare.
