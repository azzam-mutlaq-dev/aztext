# AzText visual identity

## Brand idea

AzText is a focused, deterministic toolkit for lexical text processing in Arabic, English and mixed-language input. The identity uses a compact geometric mark and a restrained dark palette to suggest clarity and technical precision.

## Color tokens

| Token | Hex | Use |
|---|---|---|
| Deep Navy | `#07111F` | Primary dark canvas |
| Midnight Navy | `#0B1930` | Secondary surfaces and gradients |
| Panel Blue | `#10233D` | Cards, terminal panels and diagrams |
| Violet | `#8B5CF6` | Primary accent and highlights |
| Cyan | `#22D3EE` | Secondary accent, links and data emphasis |
| White | `#F8FAFC` | Primary text on dark surfaces |
| Muted Blue Gray | `#A8B7CC` | Supporting text |

Use Violet and Cyan as accents, not as long text colors on light backgrounds. Keep body copy high contrast and avoid adding unrelated accent colors.

## Logo files

- `logo.svg` and `logo.png`: primary dark-background wordmark.
- `logo-light.svg` and `logo-light.png`: wordmark for light surfaces.
- `logo-mark.svg` and `logo-mark.png`: icon-only mark.

The mark combines a stylized A with a text cursor inside a hexagonal outline. Keep its aspect ratio. Leave clear space around it at least equal to the width of the cursor stroke. Do not recolor individual mark elements, add effects, or place the dark version on a similarly dark surface without a contrasting panel.

## Graphics and icons

Repository graphics use flat geometry, dark surfaces, rounded panels, thin blue-gray borders and subtle Violet-to-Cyan gradients. Capability icons are line-based and use the same gradient. Avoid gradients behind dense text and keep diagrams readable when reduced.

- `repository-banner.png` / `.svg`: 3200 × 1000 repository banner.
- `social-preview.png` / `.svg`: 2560 × 1280 social preview source.
- `feature-overview.png` / `.svg`: capability overview.
- `before-after.png` / `.svg`: real Arabic normalization example.
- `icons/*.svg`: reusable capability symbols.
- `icons/analyze.svg`: three-bar chart symbol for text analysis and statistics; retain it as a reusable brand asset.
- `../diagrams/architecture.mmd` and `../diagrams/architecture.png`: source and render of the architecture diagram.

## Typography

The source SVGs use an Inter-first sans-serif stack and a system fallback. Use a modern sans-serif for headings and body copy, with a monospace face for commands and code. Do not convert the logo text to a different typeface without updating the official vector source.

## Language and examples

All interface labels and explanatory copy in the repository's active documentation and visual identity are English. Arabic strings shown in examples are sample input data that demonstrate the product's Arabic-processing behavior. The archived Arabic documents are historical material, not active user documentation.
