"""Contributions: weekly totals, drawn the way a variable star's brightness is charted.

Each week is an observation, the curve through them is a moving average, and
the brightest week is marked with a star. Without a contribution calendar
(a run without a token) the plate shrinks to the counters alone.

Text is set in three styles only (light, regular, italic): each style in use
brings its own glyph outlines, and they are most of the file.
"""

from __future__ import annotations

from generator.motion import Motion
from generator.svg import comet, frame, num, path_def, star, star_defs
from generator.typeset import Typesetter, measure, wrap

MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")
ZH_MONTHS = tuple(f"{month}月" for month in range(1, 13))
CHART_TEXT = {
    "en": {
        "title": "Contributions",
        "caption": "contributions in the last year",
        "window_caption": "contributions in {weeks} weeks",
        "window_total": "{count:,} contributions in {weeks} weeks",
        "empty": "No contribution data yet",
        "total": "{count:,} contributions in the last year",
        "busiest": "busiest week: {peak}",
        "peak": "{count:,} in the week of {month} {day}",
        "rate": "{count:,} a week",
        "months": MONTHS,
        "mobile_months": tuple(month[0] for month in MONTHS),
        "metrics": {"year": ("in the last year", "in the last year"),
                    "stars": ("star", "stars"), "prs": ("pull request", "pull requests"),
                    "issues": ("issue", "issues"), "repos": ("repository", "repositories")},
        "separator": "; ",
        "period": ".",
    },
    "zh-CN": {
        "title": "GitHub 贡献曲线",
        "caption": "次贡献 · 过去一年",
        "window_caption": "次贡献 · 近 {weeks} 周",
        "window_total": "近 {weeks} 周共 {count:,} 次贡献",
        "empty": "暂无贡献记录",
        "total": "过去一年共 {count:,} 次贡献",
        "busiest": "贡献最多的一周为 {peak}",
        "peak": "{month}{day}日当周 · {count:,} 次",
        "rate": "每周 {count:,} 次",
        "months": ZH_MONTHS,
        "mobile_months": ZH_MONTHS,
        "metrics": {"year": ("近一年贡献", "近一年贡献"), "stars": ("星标", "星标"), "prs": ("累计 PR", "累计 PR"),
                    "issues": ("议题", "议题"), "repos": ("公开仓库", "公开仓库")},
        "separator": "，",
        "period": "。",
    },
}
MAX_NUMBERS = 3
PEAK_STAR = 6                     # the peak is drawn as bright as a repository with this many stargazers
PEAK_REACH = 12                   # pixels around the peak's star that other text keeps off
STAGGER = 0.022                   # seconds between one week rising and the next
LEVEL_SIZE, PEAK_SIZE, MONTH_SIZE = 12, 13.5, 12.5


def moving_average(values, window: int = 5) -> list:
    """Centred moving average; near either end the window shrinks to the weeks that exist."""
    half = window // 2
    out = []
    for i in range(len(values)):
        span = values[max(0, i - half):i + half + 1]
        out.append(sum(span) / len(span))
    return out


def smooth_path(points, low: float = float("-inf"), high: float = float("inf")) -> str:
    """Path data for a Catmull-Rom spline through the points, as cubic Béziers.

    A spline overshoots where the points turn sharply. With low and high given,
    the handles are kept between those two heights, and so is the whole curve.
    """
    def held(y: float) -> float:
        return min(max(y, low), high)

    d = [f"M{num(points[0][0])} {num(points[0][1])}"]
    for i in range(len(points) - 1):
        p0, p1, p2, p3 = points[max(i - 1, 0)], points[i], points[i + 1], points[min(i + 2, len(points) - 1)]
        d.append(f"C{num(p1[0] + (p2[0] - p0[0]) / 6)} {num(held(p1[1] + (p2[1] - p0[1]) / 6))} "
                 f"{num(p2[0] - (p3[0] - p1[0]) / 6)} {num(held(p2[1] - (p3[1] - p1[1]) / 6))} "
                 f"{num(p2[0])} {num(p2[1])}")
    return "".join(d)


def reference_levels(peak: int) -> list:
    """Two round values to rule the chart with: the largest of 1, 2, 2.5 or 5 times a power of ten
    that stays under peak / 2.2, and its double. Whole numbers only; nothing for a peak under 4."""
    if peak < 4:
        return []
    best, scale = 1, 1
    while scale * 22 <= peak * 10:
        for value in (scale, 2 * scale, 5 * scale // 2, 5 * scale):
            if best < value and value * 22 <= peak * 10:          # value <= peak / 2.2, in whole numbers
                best = value
        scale *= 10
    return [best, best * 2]


def _numbers(counters: dict, metrics: list, labels: dict) -> list:
    """[(value, label)] for up to three counters the data has, in the order of the config."""
    out = []
    for key in metrics:
        value = counters.get(key)
        if key in labels and isinstance(value, int) and not isinstance(value, bool):
            out.append((f"{value:,}", labels[key][0 if value == 1 else 1]))
    return out[:MAX_NUMBERS]


def _summary(series, numbers: list, text: dict) -> str:
    parts = []
    if series:
        values, dates, total, peak = series
        parts.append(text["total"].format(count=total, weeks=len(values)))
        if values[peak]:
            parts.append(text["busiest"].format(peak=_peak_text(values[peak], dates[peak], text)))
    if text["months"] == ZH_MONTHS:
        parts += [f"{label} {value}" for value, label in numbers]
    else:
        parts += [f"{value} {label}" for value, label in numbers]
    return (text["separator"].join(parts) or text["empty"]) + text["period"]


def _peak_text(value: int, day, text: dict) -> str:
    return text["peak"].format(count=value, month=text["months"][day.month - 1], day=day.day)


def _top_of_chart(px: float, py: float, span: float, levels: list, x0: float, x1: float) -> tuple:
    """Where the reference labels and the peak's name go so that neither lands on the other.

    levels is [(value, baseline, width of its label)]; span is the width of the
    peak's name (0 when there is no peak). Returns (the end of their lines the
    reference labels sit at, (x, anchor) of the peak's name, the levels whose
    label is written).

    The labels sit at the left end and the name to the left of the star when
    that is clear; otherwise the name goes to the right, or the labels move to
    the right end. A reference label is only in the way if it is at the peak's
    height. If no arrangement is clear, the label in the way is left out: its
    line stays.
    """
    values = [value for value, _baseline, _width in levels]
    if not span:
        return "left", (x0, "start"), values
    reach, gap = PEAK_REACH, 8
    in_the_way = [(value, width) for value, baseline, width in levels
                  if baseline - LEVEL_SIZE < py + reach and baseline + 3 > py - reach]
    wide = max((width for _value, width in in_the_way), default=0)
    left = (px - 16, "end") if px - 16 - span >= x0 else None        # the name left of the star
    right = (px + 16, "start") if px + 16 + span <= x1 else None     # or right of it
    if not in_the_way:
        return "left", left or right or (x0, "start"), values
    for side, name in (("left", left), ("left", right), ("right", right), ("right", left)):
        if name is None:
            continue
        begin = min(px - reach, name[0] - span if name[1] == "end" else name[0])
        end = max(px + reach, name[0] if name[1] == "end" else name[0] + span)
        if (begin >= x0 + wide + gap) if side == "left" else (end <= x1 - wide - gap):
            return side, name, values
    kept = [value for value in values if value not in {v for v, _w in in_the_way}]
    return "left", left or right or (x0, "start"), kept


def _numbers_only(numbers: list, theme, mobile: bool, ts: Typesetter, empty: str) -> tuple:
    """(height, body) of the short plate: one column per counter."""
    width, margin = (390, 24) if mobile else (850, 44)
    height = 110 if mobile else 120
    if not numbers:
        return height, ts.line(margin, height / 2 + 6, empty, 16, theme.mute, "regular")
    column = (width - 2 * margin) / MAX_NUMBERS
    size, label_size = (28, 13) if mobile else (36, 15)
    top = height / 2 + (2 if mobile else 4)
    body = []
    for k, (value, label) in enumerate(numbers):
        x = margin + k * column
        body.append(ts.line(x, top, wrap(value, size, "light", column - 12, max_lines=1)[0], size, theme.ink, "light"))
        body.append(ts.line(x + 1, top + (22 if mobile else 26), label, label_size, theme.mute, "regular"))
    return height, "".join(body)


def render(series, counters: dict, metrics: list, theme, mobile: bool = False, motion: bool = True,
           *, locale: str = "en", window=None) -> str:
    """series is what model.weekly_series returns, or None without a calendar."""
    mo, ts = Motion(motion, entrance=not theme.css), Typesetter()
    text = CHART_TEXT[locale]
    if series and window:
        values, dates, annual, _ = series
        values, dates = values[-window:], dates[-window:]
        series = values, dates, sum(values), values.index(max(values))
        counters = dict(counters, year=annual)
        text = dict(text, caption=text["window_caption"].format(weeks=len(values)),
                    total=text["window_total"])
    numbers = _numbers(counters, metrics, text["metrics"])
    width = 390 if mobile else 850
    if not series:
        height, body = _numbers_only(numbers, theme, mobile, ts, text["empty"])
        return frame(theme, width, height, body, text["title"], _summary(None, numbers, text), ts.defs(), mo)

    values, dates, total, peak = series
    height = 244 if mobile else 228
    x0, x1 = (24, width - 24) if mobile else (44, width - 44)
    base, top = height - 42, (116 if mobile else 96)
    most, weeks = max(values), len(values)

    def at_x(i: int) -> float:
        return x0 + (x1 - x0) * i / (weeks - 1) if weeks > 1 else x0

    def at_y(value: float) -> float:
        return base - (base - top) * value / most if most else base

    body = []

    # the total, as large as the line allows, and its caption right after it
    title_y, caption_size = (48, 14.5) if mobile else (52, 17)
    caption_width = measure(text["caption"], caption_size, "regular")
    size = 32 if mobile else 38
    while size > 22 and x0 + measure(f"{total:,}", size, "light") + 10 + caption_width > x1:
        size -= 2
    figure = wrap(f"{total:,}", size, "light", x1 - x0, max_lines=1)[0]
    caption_x = x0 + measure(figure, size, "light") + 10
    body.append(ts.line(x0, title_y, figure, size, theme.ink, "light"))
    caption = wrap(text["caption"], caption_size, "regular", x1 - caption_x, max_lines=1) if x1 - caption_x > 40 else []
    if caption:
        body.append(ts.line(caption_x, title_y, caption[0], caption_size, theme.mute, "regular"))
    title_end = caption_x + (measure(caption[0], caption_size, "regular") if caption else 0)

    # the other counters: a row under the title on mobile, a column each at the right on desktop
    if mobile:
        x = x0
        for value, label in numbers:
            value_width, label_width = measure(value, 17), measure(label, 13, "regular")
            if x + value_width + 5 + label_width > x1:
                break
            body.append(ts.line(x, 80, value, 17, theme.ink))
            body.append(ts.line(x + value_width + 5, 80, label, 13, theme.mute, "regular"))
            x += value_width + 5 + label_width + 14
    else:
        columns = [max(measure(value, 22, "regular"), measure(label, 13, "regular")) for value, label in numbers]
        while columns and x1 - sum(columns) - 30 * (len(columns) - 1) < title_end + 24:
            columns.pop()
        x = x1
        for (value, label), column in reversed(list(zip(numbers, columns))):
            body.append(ts.line(x, 42, value, 22, theme.ink, "regular", anchor="end"))
            body.append(ts.line(x, 60, label, 13, theme.mute, "regular", anchor="end"))
            x -= column + 30

    # reference levels and the baseline; the labels and the peak's name are placed together, further down
    levels = reference_levels(most)
    for level in levels:
        body.append(f'<path d="M{x0} {num(at_y(level))}H{x1}" stroke="{theme.faint}" stroke-dasharray="1 5"/>')
    body.append(f'<path d="M{x0} {num(base + 0.5)}H{x1}" stroke="{theme.faint}"/>')

    # the curve: written once, used for the glow, the line and the travelling light
    curve = smooth_path([(at_x(i), at_y(v)) for i, v in enumerate(moving_average(values))], top, base)
    defs = [star_defs(theme) if most else "", path_def("cv", curve),
            f'<linearGradient id="ws" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{theme.now}" '
            f'stop-opacity=".2"/><stop offset="1" stop-color="{theme.now}" stop-opacity="0"/></linearGradient>']
    body.append(f'<path d="{curve}L{x1} {base}L{x0} {base}Z" fill="url(#ws)"{mo.cls("soft", delay=1.5)}/>')
    drawing = mo.cls("ldraw", delay=0.45)
    body.append(f'<use href="#cv" stroke="{theme.now}" stroke-width="6" stroke-opacity=".1" stroke-linecap="round"{drawing}/>')
    body.append(f'<use href="#cv" stroke="{theme.now}" stroke-width="2" stroke-opacity=".95" stroke-linecap="round"{drawing}/>')

    # the weeks rise from the baseline, left to right
    radius = 3 if mobile else 3.5
    dots = []
    for i, value in enumerate(values):
        if most and i == peak:
            continue
        rising = mo.cls("rise", delay=i * STAGGER or None, vars={"d": f"{num(base - at_y(value))}px"})
        if value:
            dots.append(f'<path d="M{num(at_x(i))} {base}V{num(at_y(value))}" '
                        f'stroke="{theme.now}" stroke-opacity=".24" stroke-dasharray="2 3"/>')
        dots.append(f'<circle cx="{num(at_x(i))}" cy="{num(at_y(value))}" r="{radius if value else 2}"{rising}/>')
    body.append(f'<g fill="{theme.now}" fill-opacity=".96">{"".join(dots)}</g>')
    body.append(comet("cv", theme, mo, cycle=12, start=3.4))

    # the peak is a star, named beside it
    peak_text = _peak_text(most, dates[peak], text) if most else ""
    level_labels = {level: text["rate"].format(count=level) for level in levels}
    side, (label_x, anchor), shown = _top_of_chart(
        at_x(peak), at_y(most), measure(peak_text, PEAK_SIZE) if most else 0,
        [(level, at_y(level) - 5, measure(label, LEVEL_SIZE)) for level, label in level_labels.items()], x0, x1)
    for level in shown:
        body.append(ts.line(x0 if side == "left" else x1, at_y(level) - 5, level_labels[level], LEVEL_SIZE, theme.mute,
                            anchor="start" if side == "left" else "end"))
    if most:
        px, py = at_x(peak), at_y(most)
        body.append(f'<path d="M{num(px)} {base}V{num(py)}" stroke="{theme.year}" '
                    'stroke-opacity=".55" stroke-dasharray="2 3"/>')
        body.append(f'<g transform="translate({num(px)} {num(py)})"><g{mo.cls("pop", delay=peak * STAGGER + 0.2)}>'
                    f'{star(PEAK_STAR, "year", theme, mo)}</g></g>')
        body.append(ts.line(label_x, py + 4, peak_text, PEAK_SIZE, theme.ink, "regular", anchor,
                            mo.cls("soft", delay=peak * STAGGER + 0.5)))

    # Short windows show week starts. On phones, leave room between the dates.
    months = text["mobile_months" if mobile else "months"]
    if window and weeks <= 16:
        step = 2 if mobile else 1
        ticks = [(i, f"{day.month}/{day.day}") for i, day in enumerate(dates)
                 if (weeks - i - 1) % step == 0]
    else:
        ticks = [(i, months[day.month - 1]) for i, day in enumerate(dates)
                 if i and day.month != dates[i - 1].month and (not mobile or day.month % 2)]
    for i, label in ticks:
        body.append(f'<path d="M{num(at_x(i))} {base}v5" stroke="{theme.mute}"/>')
        body.append(ts.line(at_x(i), base + 20, label, MONTH_SIZE, theme.mute, anchor="middle"))

    defs.append(ts.defs())
    return frame(theme, width, height, "".join(body), text["title"], _summary(series, numbers, text), "".join(defs), mo)
