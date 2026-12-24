# Galaxy Profile source

The generator and its associated tools come from [vinimlo/galaxy-profile](https://github.com/vinimlo/galaxy-profile/tree/ca7706590fe6f3f012b3e63e4ff5d101380f60b2) and are distributed under [GPL-3.0](LICENSE). Fonts are distributed under their respective SIL Open Font Licenses in [assets/fonts](assets/fonts).

This repository adds a profile-specific README, configuration, generated SVGs, and a refresh workflow. Run `pip install -r requirements.txt` and `python -m generator.main` from the repository root to regenerate the SVGs.

The contribution chart supports Simplified Chinese via `stats.locale: zh-CN` in `config.yml`. The default locale is `en`.

Set `profile.observatory: true` to add the gradient background and animated orbit to the galaxy header. The orbit respects the existing motion setting and the visitor's reduced-motion preference.
This style is generated as `observatory-header*.svg` so it has distinct URLs from the classic header.

## Profile display

With `profile.adaptive: true`, the header and activity chart each use a transparent SVG per layout. The README selects the mobile layout at 600 px and below. Inside the image, `prefers-color-scheme` follows the embedding page’s color scheme. The palette stays responsive even with motion disabled. The initial frame includes every label and data point.

`projects[].label` sets the short name on the star map. `stats.weeks` selects how many calendar weeks to plot, including the current partial week. The `year` counter keeps GitHub’s rolling annual total. A scheduled refresh uses the workflow token and public data. Run `python -m unittest discover -s tests` for offline checks.
