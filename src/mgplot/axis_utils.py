"""Provide functions to work with categorical axis in Matplotlib.

It includes functions to check if the index is categorical, map PeriodIndex to RangeIndex,
and set labels for date-like PeriodIndex.

It also provides utilities for labelling and selecting ticks for various date-like frequencies
such as days, months, quarters, and years.
"""

import calendar
import itertools
import math
from collections.abc import Callable
from enum import Enum
from typing import Any, Final

from matplotlib.axes import Axes
from pandas import Index, Period, PeriodIndex, RangeIndex, Timedelta, Timestamp, date_range, period_range
from pandas.api.types import is_string_dtype

from mgplot.settings import DataT


def map_stringindex(data: DataT) -> tuple[DataT, list[str]] | None:
    """Map a string (object) index to an integer RangeIndex.

    Returns None if the index is not a string/object type.
    Otherwise, replaces the index with RangeIndex(0, 1, 2, ...)
    and returns the reindexed data along with the original labels.
    """
    if not hasattr(data.index, "dtype") or not is_string_dtype(data.index.dtype):
        return None
    labels = [str(x) for x in data.index]
    data.index = RangeIndex(start=0, stop=len(data))
    return data, labels


_AXES_PERIOD_ATTR: Final[str] = "_mgplot_period"
_AXES_LABEL_OPTS_ATTR: Final[str] = "_mgplot_label_opts"
DEFAULT_REFRESH_TICKS: Final[int] = 10


def register_label_options(
    axes: Axes,
    *,
    max_ticks: int | None = None,
    rotation: float | None = None,
    tick_relabel: Callable[[str], str] | None = None,
) -> None:
    """Merge non-None tick-label options into the options stashed on an Axes.

    Stashed options (max_ticks, rotation, tick_relabel) are re-read by
    refresh_period_labels(), so settings made at plot time survive the
    label refresh that finalise_plot() performs just before saving.
    """
    options = {"max_ticks": max_ticks, "rotation": rotation, "tick_relabel": tick_relabel}
    stash: dict[str, Any] = getattr(axes, _AXES_LABEL_OPTS_ATTR, {})
    stash.update({k: v for k, v in options.items() if v is not None})
    setattr(axes, _AXES_LABEL_OPTS_ATTR, stash)


def get_label_options(axes: Axes) -> dict[str, Any]:
    """Return the stashed tick-label options for an axes (empty dict if none)."""
    return getattr(axes, _AXES_LABEL_OPTS_ATTR, {})


def register_period_axes(axes: Axes, p: PeriodIndex) -> None:
    """Record the PeriodIndex freq+range on an Axes.

    First call on an axes stashes (freq, min_ordinal, max_ordinal).
    Later calls on the same axes must use the same freq — otherwise the ordinals
    live in different spaces and any further plotting is meaningless. Ordinal
    range is always widened (never shrunk) so labels keep spanning everything
    ever plotted on the axes.

    Raises ValueError if a later call's freq does not match the stashed freq.
    """
    freq = p.freqstr
    new_min = int(p.min().ordinal)
    new_max = int(p.max().ordinal)
    existing = getattr(axes, _AXES_PERIOD_ATTR, None)
    if existing is None:
        setattr(axes, _AXES_PERIOD_ATTR, (freq, new_min, new_max))
        return
    exist_freq, exist_min, exist_max = existing
    if exist_freq != freq:
        raise ValueError(
            f"Cannot mix PeriodIndex frequencies on one axes: existing {exist_freq!r}, new {freq!r}",
        )
    setattr(
        axes,
        _AXES_PERIOD_ATTR,
        (exist_freq, min(exist_min, new_min), max(exist_max, new_max)),
    )


def get_period_axes(axes: Axes) -> tuple[str, int, int] | None:
    """Return the stashed (freq, min_ordinal, max_ordinal) for an axes, or None."""
    return getattr(axes, _AXES_PERIOD_ATTR, None)


# --- bar axes: an OHLC chart puts its bars at x = 0, 1, 2 ... with no space for closed time
_AXES_BARS_ATTR: Final[str] = "_mgplot_bars"


def register_bar_axes(axes: Axes, bars: PeriodIndex) -> None:
    """Record the bars of an OHLC chart on its Axes: the bar at position i is bars[i].

    Raises ValueError if the axes already holds a chart, as its x-coordinates would mean
    something else.
    """
    if get_bar_axes(axes) is not None or get_period_axes(axes) is not None:
        raise ValueError("An OHLC chart needs an axes of its own: this axes already holds a chart")
    setattr(axes, _AXES_BARS_ATTR, bars)


def get_bar_axes(axes: Axes) -> PeriodIndex | None:
    """Return the bars recorded on an OHLC chart's Axes, or None for any other axes."""
    bars = getattr(axes, _AXES_BARS_ATTR, None)
    return bars if isinstance(bars, PeriodIndex) else None


def refuse_bar_axes(axes: object, caller: str) -> None:
    """Raise ValueError if axes is an OHLC chart, for plots that cannot be placed on its bars."""
    if isinstance(axes, Axes) and get_bar_axes(axes) is not None:
        raise ValueError(f"{caller}() cannot be layered on an OHLC chart")


def bar_positions(bars: PeriodIndex, periods: PeriodIndex, caller: str) -> list[int]:
    """Return the x-position of each period on an OHLC chart with these bars.

    Raises ValueError if the frequencies differ or any period is not one of the bars:
    only series built on the chart's own bars (a moving average of the closes, say) can
    be drawn on it.
    """
    if periods.freqstr != bars.freqstr:
        raise ValueError(
            f"{caller}: data freq {periods.freqstr!r} does not match the OHLC chart's freq {bars.freqstr!r}",
        )
    positions = bars.get_indexer(periods)
    absent = periods[positions < 0]
    if len(absent):
        raise ValueError(
            f"{caller}: {len(absent)} periods are not bars of the OHLC chart (first: {absent[0]})",
        )
    return [int(position) for position in positions]


def map_periodindex(data: DataT, axes: Axes | None = None) -> tuple[DataT, PeriodIndex] | None:
    """Map a PeriodIndex to an integer index: Period ordinals, or bar positions on an OHLC chart.

    Raises ValueError for data without a PeriodIndex on an OHLC chart: it has no bars to sit on.
    """
    bars = get_bar_axes(axes) if axes is not None else None
    if not isinstance(data.index, PeriodIndex):
        if bars is not None:
            raise ValueError("map_periodindex: only data with a PeriodIndex can be drawn on an OHLC chart")
        return None
    og_index = PeriodIndex(data.index.copy())  # mypy
    if bars is not None:
        data.index = Index(bar_positions(bars, og_index, "map_periodindex"))
        return data, og_index
    complete = data.index.max().ordinal - data.index.min().ordinal == len(data.index) - 1
    if complete and (data.index.is_monotonic_decreasing or data.index.is_monotonic_increasing):
        data.index = RangeIndex(
            start=og_index[0].ordinal,
            stop=og_index[-1].ordinal + (1 if og_index[0] < og_index[-1] else -1),
        )
    else:
        # not complete, so we will map to ordinals individually
        data.index = Index(i.ordinal for i in og_index)

    if len(data.index) != len(og_index):
        raise ValueError("Internal error: Mapped PeriodIndex, but the lengths do not match.")
    return data, og_index


class DateLike(Enum):
    """Recognised date-like PeriodIndex frequencies."""

    YEARS = 1
    QUARTERS = 2
    MONTHS = 3
    DAYS = 4
    BAD = 5
    HOURS = 6
    MINUTES = 7
    WEEKS = 8


frequencies = {
    # freq: [Periods from smaller to larger]
    "min": [DateLike.MINUTES, DateLike.HOURS, DateLike.DAYS, DateLike.MONTHS, DateLike.YEARS],
    "h": [DateLike.HOURS, DateLike.DAYS, DateLike.MONTHS, DateLike.YEARS],
    "D": [DateLike.DAYS, DateLike.MONTHS, DateLike.YEARS],
    "W": [DateLike.WEEKS, DateLike.MONTHS, DateLike.YEARS],
    "M": [DateLike.MONTHS, DateLike.YEARS],
    "Q": [DateLike.QUARTERS, DateLike.YEARS],
    "Y": [DateLike.YEARS],
}

r_freqs = {v[0]: k for k, v in frequencies.items()}

# an OHLC chart's daily bars can also tick each week, on the weekend session boundaries
bar_frequencies = frequencies | {"D": [DateLike.DAYS, DateLike.WEEKS, DateLike.MONTHS, DateLike.YEARS]}

intervals = {
    DateLike.YEARS: [1, 2, 3, 4, 5, 10, 20, 40, 50, 100, 200, 400, 500, 1000],
    DateLike.QUARTERS: [1, 2],
    DateLike.MONTHS: [1, 2, 3, 4, 6],
    DateLike.DAYS: [1, 2, 3, 4, 7, 14],
    DateLike.WEEKS: [1, 2, 4],
    DateLike.HOURS: [1, 2, 3, 4, 6, 12],  # each divides a day, so ticks repeat at the same times
    DateLike.MINUTES: [1, 2, 5, 10, 15, 30],  # each divides an hour
}

INTRADAY: Final[tuple[str, ...]] = ("min", "h")  # base codes of intraday PeriodIndex frequencies


def base_freq(p: PeriodIndex) -> str:
    """Return the base code of a PeriodIndex frequency: "min", "h", or the first letter (D, M, Q, Y ...).

    Intraday frequencies carry a multiple ("5min", "2h"), so they are read from the rule
    code; the others keep the first letter of freqstr ("Q-DEC" is "Q").
    """
    code = p.freq.rule_code if p.freq is not None else ""
    return code if code in INTRADAY else p.freqstr[0].upper()


def get_count(p: PeriodIndex, max_ticks: int) -> tuple[int, DateLike, int]:
    """Work out the label frequency and interval for a date-like PeriodIndex.

    Args:
        p: PeriodIndex - the PeriodIndex
        max_ticks: int - the maximum number of ticks [suggestive]

    Returns a tuple:
        the roughly anticipated number of ticks to highlight: int
        the type of ticks to highlight (eg. days/months/quarters/years): str
        the tick interval (ie. number of days/months/quarters/years): int

    """
    # --- sanity checks
    error = (0, DateLike.BAD, 0)
    if p.empty:
        return error
    freq: str = base_freq(p)
    if freq not in frequencies:
        print(f"Unrecognised date-like PeriodIndex frequency {freq}")
        return error

    # --- calculate
    for test_freq in frequencies[freq]:
        r_freq = r_freqs[test_freq]
        for interval in intervals[test_freq]:
            count = (
                p.max().asfreq(r_freq, how="end").ordinal - p.min().asfreq(r_freq, how="end").ordinal + 1
            ) // interval
            if count <= max_ticks:
                return count, test_freq, interval
    return error


def day_labeller(labels: dict[Period, str]) -> dict[Period, str]:
    """Label the selected days."""

    def add_month(label: str, month: str) -> str:
        return f"{label}\n{month}"

    def add_year(label: str, year: str, current_month: str) -> str:
        days_only = 2
        # Fix: month variable should be current_month parameter
        label = label.replace("\n", " ") if len(label) > days_only else f"{label} {current_month}"
        return f"{label}\n{year}"

    if not labels:
        return labels

    start = min(labels.keys())
    month_previous: str = calendar.month_abbr[start.month - 1 if start.month > 1 else 12]
    year_previous: str = str(start.year if start.month > 1 else start.year - 1)
    final_year = str(start.year) == year_previous

    for period in sorted(labels.keys()):
        label = str(period.day)
        month = calendar.month_abbr[period.month]
        year = str(period.year)

        if month_previous != month:
            label = add_month(label, month)
            month_previous = month

        if year_previous != year:
            final_year = False
            label = add_year(label, year, month)
            year_previous = year

        labels[period] = label

    if final_year and labels:
        final_period = max(labels.keys())
        final_month = calendar.month_abbr[final_period.month]
        final_year_str = str(final_period.year)
        labels[final_period] = add_year(labels[final_period], final_year_str, final_month)

    return labels


def month_locator(p: PeriodIndex, interval: int) -> dict[Period, str]:
    """Select the months to label."""
    subset = PeriodIndex([c for c in p if c.day == 1]) if p.freqstr[0] == "D" else p

    start = 0
    if interval > 1:
        mod_months = [(c.month - 1) % interval for c in subset]
        start = mod_months.index(0) if 0 in mod_months else 0
    return dict.fromkeys(subset[start::interval], "")


def month_labeller(labels: dict[Period, str]) -> dict[Period, str]:
    """Label the selected months."""
    if not labels:
        return labels

    start = min(labels.keys())
    year_previous: str = str(start.year)
    final_year = True

    for period in sorted(labels.keys()):
        label = calendar.month_abbr[period.month]
        year = str(period.year)

        if year_previous != year:
            label = year
            year_previous = year
            final_year = False
        elif period.month == 1:
            label = year
            final_year = False

        labels[period] = label

    if final_year:
        final_period = max(labels.keys())
        label = labels[final_period]
        year = str(final_period.year)
        label = f"{label}\n{year}"
        labels[final_period] = label

    return labels


def qtr_locator(p: PeriodIndex, interval: int) -> dict[Period, str]:
    """Select the quarters to label."""
    start = 0
    if interval > 1:
        mod_qtrs = [(c.quarter - 1) % interval for c in p]
        start = mod_qtrs.index(0) if 0 in mod_qtrs else 0
    return dict.fromkeys(p[start::interval], "")


def qtr_labeller(labels: dict[Period, str]) -> dict[Period, str]:
    """Label the selected quarters."""
    if not labels:
        return labels

    final_year = True
    for period in sorted(labels.keys()):
        quarter = period.quarter
        label = f"Q{quarter}"
        if quarter == 1:
            final_year = False
            label = f"{period.year}"
        labels[period] = label

    if final_year:
        final_period = max(labels.keys())
        label = labels[final_period]
        year = str(final_period.year)
        label = f"{label}\n{year}"
        labels[final_period] = label

    return labels


def year_locator(p: PeriodIndex, interval: int) -> dict[Period, str]:
    """Select the years to label."""
    match p.freqstr[0]:
        case "D":
            subset = PeriodIndex([c for c in p if c.month == 1 and c.day == 1])
        case "M":
            subset = PeriodIndex([c for c in p if c.month == 1])
        case "Q":
            subset = PeriodIndex([c for c in p if c.quarter == 1])
        case _:
            subset = p

    start = 0
    if interval > 1:
        mod_years = [c.year % interval for c in subset]
        start = mod_years.index(0) if 0 in mod_years else 0
    return dict.fromkeys(subset[start::interval], "")


def year_labeller(labels: dict[Period, str]) -> dict[Period, str]:
    """Label the selected years."""
    if not labels:
        return labels

    for period in sorted(labels.keys()):
        label = str(period.year)
        labels[period] = label
    return labels


def intraday_locator(p: PeriodIndex, date_like: DateLike, interval: int) -> dict[Period, str]:
    """Select the ticks for an intraday PeriodIndex: round times, as Periods of p's frequency.

    Tick times are generated directly (every interval minutes or hours from midnight, each
    interval-th day, the first of each interval-th month or year) rather than picked from p,
    because a multi-minute range rebuilt from axis limits need not fall on round minutes.
    """
    first = Timestamp(p.min().start_time)
    last = Timestamp(p.max().start_time)
    match date_like:
        case DateLike.MINUTES:
            times = date_range(first.ceil(f"{interval}min"), last, freq=f"{interval}min")
        case DateLike.HOURS:
            times = date_range(first.ceil(f"{interval}h"), last, freq=f"{interval}h")
        case DateLike.DAYS:
            times = date_range(first.ceil("D"), last, freq="D")[::interval]
        case DateLike.MONTHS:
            times = date_range(first.ceil("D"), last, freq="MS")
            times = times[(times.month - 1) % interval == 0]
        case _:
            times = date_range(first.ceil("D"), last, freq="YS")
            times = times[times.year % interval == 0]
    return {Period(t, freq=p.freqstr): "" for t in times}


def intraday_labeller(labels: dict[Period, str]) -> dict[Period, str]:
    """Label hour or minute ticks with the time, adding the date at each new day.

    The first tick, and the first of each new year, also carry the year.
    """
    previous: Period | None = None
    for period in sorted(labels.keys()):
        label = f"{period.hour:02d}:{period.minute:02d}"
        if previous is None or (period.year, period.month, period.day) != (
            previous.year,
            previous.month,
            previous.day,
        ):
            label = f"{label}\n{period.day} {calendar.month_abbr[period.month]}"
            if previous is None or period.year != previous.year:
                label = f"{label} {period.year}"
        labels[period] = label
        previous = period
    return labels


def make_intraday_labels(p: PeriodIndex, date_like: DateLike, interval: int) -> dict[Period, str]:
    """Select and label the ticks for an intraday PeriodIndex."""
    labels = intraday_locator(p, date_like, interval)
    match date_like:
        case DateLike.MINUTES | DateLike.HOURS:
            return intraday_labeller(labels)
        case DateLike.DAYS:
            return day_labeller(labels)
        case DateLike.MONTHS:
            return month_labeller(labels)
        case _:
            return year_labeller(labels)


def make_weekly_labels(p: PeriodIndex, date_like: DateLike, interval: int) -> dict[Period, str]:
    """Select and label the ticks for a complete weekly PeriodIndex, by each week's start date.

    Week ticks fall every interval weeks; month and year ticks on the first week starting in
    each (interval-th) month or year. A weekly Period's day and month attributes describe its
    last day, so ticks are chosen and labelled from start dates: each chosen week stands in
    as a daily, monthly or yearly Period for the existing labellers.
    """
    starts = p.start_time
    previous = starts - Timedelta(days=7)
    match date_like:
        case DateLike.WEEKS:
            chosen = list(range(0, len(p), interval))
            proxy_freq, labeller = "D", day_labeller
        case DateLike.MONTHS:
            chosen = [
                i
                for i in range(len(p))
                if starts[i].month != previous[i].month and (starts[i].month - 1) % interval == 0
            ]
            proxy_freq, labeller = "M", month_labeller
        case _:
            chosen = [
                i
                for i in range(len(p))
                if starts[i].year != previous[i].year and starts[i].year % interval == 0
            ]
            proxy_freq, labeller = "Y", year_labeller
    weeks = {Period(starts[i], freq=proxy_freq): p[i] for i in chosen}
    return {weeks[proxy]: label for proxy, label in labeller(dict.fromkeys(weeks, "")).items()}


def make_labels(p: PeriodIndex, max_ticks: int) -> dict[Period, str]:
    """Provide a dictionary of labels for the date-like PeriodIndex.

    Args:
        p: PeriodIndex - the PeriodIndex
        max_ticks: int - the maximum number of ticks [suggestive]

    Returns a dictionary:
        keys are the Periods to label
        values are the labels to apply

    """
    labels: dict[Period, str] = {}
    min_ticks: Final[int] = 4
    max_ticks = max(max_ticks, min_ticks)
    count, date_like, interval = get_count(p, max_ticks)
    if date_like == DateLike.BAD:
        return labels

    if base_freq(p) in INTRADAY:
        return make_intraday_labels(p, date_like, interval)

    target_freq = r_freqs[date_like]
    try:
        complete = period_range(start=p.min(), end=p.max(), freq=p.freqstr)
    except (ValueError, TypeError) as e:
        print(f"Error creating period range: {e}")
        return labels

    if base_freq(p) == "W":
        return make_weekly_labels(complete, date_like, interval)

    match target_freq:
        case "D":
            second_interval: Final[int] = 2
            if interval == second_interval and count % second_interval == 0:
                start = 0
            else:
                start = interval // second_interval
            labels = dict.fromkeys(complete[start::interval], "")
            labels = day_labeller(labels)

        case "M":
            labels = month_locator(complete, interval)
            labels = month_labeller(labels)

        case "Q":
            labels = qtr_locator(complete, interval)
            labels = qtr_labeller(labels)

        case "Y":
            labels = year_locator(complete, interval)
            labels = year_labeller(labels)

    return labels


def make_ilabels(
    p: PeriodIndex,
    max_ticks: int,
    tick_relabel: Callable[[str], str] | None = None,
) -> tuple[list[int], list[str]]:
    """From a PeriodIndex, create a list of integer ticks and ticklabels.

    Args:
        p: PeriodIndex - the PeriodIndex
        max_ticks: int - the maximum number of ticks [suggestive]
        tick_relabel: optional callable applied to each generated label
            string (after the contextual labellers have run).

    Returns a tuple:
        list of integer ticks
        list of tick label strings

    """
    labels = make_labels(p, max_ticks)
    ticks = [x.ordinal for x in sorted(labels.keys())]
    ticklabels = [labels[x] for x in sorted(labels.keys())]
    if tick_relabel is not None:
        ticklabels = [tick_relabel(label) for label in ticklabels]

    return ticks, ticklabels


MINUTES_PER_HOUR: Final[int] = 60
MIN_BAR_TICKS: Final[int] = 4  # fewer ticks than this on an OHLC chart, and a finer unit is used
MIN_SPACED_TICKS: Final[int] = 2  # an OHLC chart with more ticks than this is checked for crowding
CROWDED_SHARE: Final[float] = 0.5  # a tick nearer its successor than this share of the usual spacing goes
BAR_EDGE: Final[float] = 0.5  # half a bar slot: a tick between two bars sits this far left of the later
FIRST_BAR_GRACE_DAYS: Final[int] = 3  # a first bar this near its month's start opens it (weekend, holiday)


def bar_tick_positions(
    bars: PeriodIndex,
    date_like: DateLike,
    interval: int,
    *,
    opening: bool = True,
) -> list[int]:
    """Select the bars to tick on an OHLC chart, for one tick unit and interval.

    Minute and hour ticks fall on bars at round times of day. Coarser ticks fall on the first
    bar of each interval-th day, week, month, quarter or year. The first bar's own month,
    quarter or year is ticked only when that bar falls within FIRST_BAR_GRACE_DAYS of its
    first day (a chart from the first trading day of August), and opening is True; a chart that
    starts part-way through it gets no tick there. opening=False leaves that tick out, so that
    counting ticks to choose a unit is not changed by it.
    """
    starts = bars.start_time
    match date_like:
        case DateLike.MINUTES:
            minutes = starts.hour * MINUTES_PER_HOUR + starts.minute
            return [i for i in range(len(bars)) if minutes[i] % interval == 0]
        case DateLike.HOURS:
            return [i for i in range(len(bars)) if starts[i].minute == 0 and starts[i].hour % interval == 0]
        case DateLike.DAYS:
            keys: list[object] = list(starts.normalize())
        case DateLike.WEEKS:
            iso = starts.isocalendar()  # weekly bars: each bar is its own week
            keys = list(zip(iso["year"], iso["week"], strict=True))
        case DateLike.MONTHS:
            keys = list(zip(starts.year, starts.month, strict=True))
        case DateLike.QUARTERS:
            keys = list(zip(starts.year, starts.quarter, strict=True))
        case _:
            keys = list(starts.year)
    firsts = [i for i in range(len(bars)) if i == 0 or keys[i] != keys[i - 1]]
    if date_like in (DateLike.DAYS, DateLike.WEEKS):
        return firsts[::interval]
    numbers = {DateLike.MONTHS: starts.month - 1, DateLike.QUARTERS: starts.quarter - 1}.get(
        date_like,
        starts.year,
    )
    period_freq = {DateLike.MONTHS: "M", DateLike.QUARTERS: "Q"}.get(date_like, "Y")
    first_day = starts[0].normalize()
    days_in = (first_day - first_day.to_period(period_freq).start_time).days  # first bar's day in its period
    opens_period = opening and days_in <= FIRST_BAR_GRACE_DAYS
    return [i for i in firsts if (i > 0 or opens_period) and numbers[i] % interval == 0]


def bar_tick_labels(bars: PeriodIndex, positions: list[int], date_like: DateLike) -> list[str]:
    """Label the ticked bars of an OHLC chart with the existing contextual labellers.

    Each ticked bar stands in as a Period of the tick unit (a minute, day, month ...), so the
    labellers add the month and year where they change, as on other mgplot date axes.
    """
    proxy_freq, labeller = {
        DateLike.MINUTES: ("min", intraday_labeller),
        DateLike.HOURS: ("min", intraday_labeller),
        DateLike.DAYS: ("D", day_labeller),
        DateLike.WEEKS: ("D", day_labeller),
        DateLike.MONTHS: ("M", month_labeller),
        DateLike.QUARTERS: ("Q", qtr_labeller),
    }.get(date_like, ("Y", year_labeller))
    proxies = [Period(bars[i].start_time, freq=proxy_freq) for i in positions]
    labels = labeller(dict.fromkeys(proxies, ""))
    return [labels[proxy] for proxy in proxies]


def make_bar_ilabels(
    bars: PeriodIndex,
    max_ticks: int,
    tick_relabel: Callable[[str], str] | None = None,
) -> tuple[list[float], list[str]]:
    """Create the x-ticks and tick labels for an OHLC chart, from its bars.

    The coarsest unit giving MIN_BAR_TICKS to max_ticks ticks wins, at its smallest such
    interval (a week of hourly bars gets day ticks, one day of minute bars hour ticks); failing
    that, the finest unit and interval giving no more than max_ticks. Ticks of the bars' own
    unit (and minute or hour ticks) sit on their bar; coarser ticks sit on the edge before
    the first bar of their day, week, month or year, where a session-boundary line usually
    falls. Daily bars can take week ticks, which land on the weekend boundaries.
    A tick crowding the next one (a session's last hour against the next session's first) is
    dropped, keeping the later.
    """
    if bars.empty:
        return [], []
    units = bar_frequencies.get(base_freq(bars), bar_frequencies["D"])
    candidates = [(unit, interval) for unit in units for interval in intervals[unit]]
    # the unit is chosen without the first bar's own month (or quarter, year); see bar_tick_positions()
    counts = {candidate: len(bar_tick_positions(bars, *candidate, opening=False)) for candidate in candidates}
    fitting = [candidate for candidate in candidates if counts[candidate] <= max_ticks]
    enough = [candidate for candidate in fitting if counts[candidate] >= MIN_BAR_TICKS]
    if enough:
        coarsest = max(units.index(unit) for unit, _ in enough)
        date_like, interval = next(c for c in enough if units.index(c[0]) == coarsest)
    else:
        date_like, interval = fitting[0] if fitting else candidates[-1]
    positions = bar_tick_positions(bars, date_like, interval)
    if len(positions) > MIN_SPACED_TICKS:
        # closed time takes no space, so a session's last tick can crowd the next session's
        # first: drop a tick closer than CROWDED_SHARE of the usual spacing to the next tick
        spacings = sorted(b - a for a, b in itertools.pairwise(positions))
        crowded = CROWDED_SHARE * spacings[len(spacings) // 2]
        positions = [
            a for a, b in zip(positions, [*positions[1:], None], strict=True) if b is None or b - a >= crowded
        ]
    labels = bar_tick_labels(bars, positions, date_like)
    on_bar = date_like in (DateLike.MINUTES, DateLike.HOURS, units[0])
    ticks = [float(i) if on_bar else i - BAR_EDGE for i in positions]
    if tick_relabel is not None:
        labels = [tick_relabel(label) for label in labels]
    return ticks, labels


def refresh_period_labels(axes: Axes, max_ticks: int | None = None) -> None:
    """Regenerate x-axis tick labels from the stashed period range and current xlim.

    No-op when the axes has no period stash. Uses the wider of the stash and
    the current xlim so that artists added after the most recent set_labels()
    call (e.g. axvspan/axvline in finalise_plot) still get covered by ticks.

    Label options (max_ticks, rotation, tick_relabel) stashed by set_labels()
    are honoured, so a refresh reproduces what the plot function originally
    built. An explicit max_ticks argument overrides the stashed value.

    An OHLC chart's labels come from its bars instead (see make_bar_ilabels()).
    """
    options = get_label_options(axes)
    if max_ticks is None:
        stashed = options.get("max_ticks", DEFAULT_REFRESH_TICKS)
        max_ticks = stashed if isinstance(stashed, int) else DEFAULT_REFRESH_TICKS
    bars = get_bar_axes(axes)
    if bars is not None:
        bar_ticks, bar_labels = make_bar_ilabels(bars, max_ticks, options.get("tick_relabel"))
        axes.set_xticks(bar_ticks)
        axes.set_xticklabels(bar_labels, rotation=options.get("rotation", 0), ha="center")
        return
    stash = get_period_axes(axes)
    if stash is None:
        return
    freq, stash_min, stash_max = stash
    xlim = axes.get_xlim()
    # round inwards: only periods inside the view get a label. A bar chart's limits sit
    # half a bar beyond its end bars, and truncating them named the neighbouring period,
    # whose tick set_xticks then widened the axis to show.
    x_min = min(stash_min, math.ceil(xlim[0]))
    x_max = max(stash_max, math.floor(xlim[1]))

    full_range = period_range(
        start=Period(ordinal=x_min, freq=freq),
        end=Period(ordinal=x_max, freq=freq),
        freq=freq,
    )

    ticks, ticklabels = make_ilabels(full_range, max_ticks, options.get("tick_relabel"))
    axes.set_xticks(ticks)
    axes.set_xticklabels(ticklabels, rotation=options.get("rotation", 0), ha="center")


def set_labels(
    axes: Axes,
    p: PeriodIndex,
    max_ticks: int = 10,
    *,
    rotation: float | None = None,
    tick_relabel: Callable[[str], str] | None = None,
) -> None:
    """Set the x-axis labels for a date-like PeriodIndex.

    Registers the PeriodIndex on the axes (see register_period_axes()). When
    multiple series are plotted on the same axes, the stashed ordinal range is
    the union of everything plotted so far, so ticks always span the full
    extent of all plotted data. On an OHLC chart nothing is registered: its
    labels come from its bars.

    The label options are stashed on the axes so that later refreshes
    (including the one in finalise_plot()) reproduce them.

    Args:
        axes: Axes - the axes to set the labels on
        p: PeriodIndex - the PeriodIndex (registers freq and ordinal range)
        max_ticks: int - the maximum number of ticks [suggestive]
        rotation: optional rotation (degrees) for the tick labels
        tick_relabel: optional callable applied to each label string after
            the contextual labellers have run (e.g. shorten years to two
            digits).

    """
    if get_bar_axes(axes) is None:  # an OHLC chart is labelled from its bars, not p
        register_period_axes(axes, p)
    register_label_options(axes, max_ticks=max_ticks, rotation=rotation, tick_relabel=tick_relabel)
    refresh_period_labels(axes)
