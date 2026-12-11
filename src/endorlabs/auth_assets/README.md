# Auth page atmosphere

Localhost OAuth pages use a **procedural canvas forest** ported from the
Endor Labs marketing CTA (homepage motion ``Vt`` / ``.em-forest-cv``).
Do not hotlink Webflow CDN assets at runtime.

Pages follow ``prefers-color-scheme``. Reduced motion bakes a static forest
(no grow-in / glyph flicker).

| File | Notes |
| ---- | ----- |
| `forest-canvas.js` | ~7 KiB procedural glyph forest + mount boot |
| `auth-noise.webp` | Soft grain (`cta-noise-v2.webp`); kept unused by default |

Removed:

- `auth-forest.webp` (`cta-forest-2160.webp`) — replaced by canvas forest
- `auth-hero-bg.webp` / glyphs / band-blob — dropped after earlier QA

Source reference: Endor Labs marketing site Webflow CTA; vendored logic only.
