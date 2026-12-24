"""Render every plate in every variant.

RENDERERS is the list of plates: file stem -> function of the data snapshot,
the config, a theme, the mobile flag and the motion flag. Tests iterate over
it, so a new plate gets the whole contract battery by being listed here.
"""

from __future__ import annotations

from generator import model
from generator.plates import VARIANTS, contributions, featured, galaxy, languages
from generator.themes import adaptive_theme, get_theme

RENDERERS = {
    "galaxy-header": lambda snap, config, theme, mobile, motion:
        galaxy.render(model.galaxy(snap, config), config["profile"], theme, mobile, motion, seed=snap.login),
    "stats-card": lambda snap, config, theme, mobile, motion:
        contributions.render(model.weekly_series(snap), snap.counters, config["stats"]["metrics"], theme, mobile,
                             motion, locale=config["stats"].get("locale", "en"), window=config["stats"].get("weeks")),
    "tech-stack": lambda snap, config, theme, mobile, motion:
        languages.render(model.language_shares(snap, config["languages"]["exclude"],
                                               config["languages"]["max_display"]),
                         config["galaxy_arms"], theme, mobile, motion),
    "projects-constellation": lambda snap, config, theme, mobile, motion:
        featured.render(model.featured(snap, config), theme, mobile, motion),
}


def render_all(config: dict, snap) -> dict:
    """Adaptive headers and charts need one file per size, other plates keep both modes."""
    themes = config["themes"]
    files = {}
    for stem, render in RENDERERS.items():
        if stem == "galaxy-header" and config["profile"].get("observatory"):
            stem = "observatory-header"
        if config["profile"].get("adaptive") and stem in ("observatory-header", "galaxy-header", "stats-card"):
            theme = adaptive_theme(themes)
            for suffix, mobile in (("", False), ("-mobile", True)):
                files[f"{stem}{suffix}.svg"] = render(snap, config, theme, mobile, config["motion"])
            continue
        for suffix, mode, mobile in VARIANTS:
            theme = get_theme(themes[mode], mode, themes["overrides"])
            files[f"{stem}{suffix}.svg"] = render(snap, config, theme, mobile, config["motion"])
    return files
