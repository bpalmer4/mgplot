Version 0.3.9 - released 05-Dec-2026 (Canberra Australia)

* minor changes
    - ohlc_plot() and share_bars(): x-gridlines at the ticks on every chart, with the session
      boundaries drawn over them; a chart with 1 to max_boundaries boundaries had no
      x-gridlines, so one gap in the data (a missing day of a 24/7 market) removed them all.
      boundaries=False still gives no vertical lines.
    - ohlc_plot(): a chart that starts within three days of a month's (quarter's, year's) first
      day ticks that month at its left edge; the first month was never ticked, as the chart
      might start part-way through it. The choice between month and week ticks is unchanged.

Version 0.3.8 - released 01-Dec-2026 (Canberra Australia)

* minor changes
    - ohlc_plot() and share_bars(): a chart with more than max_boundaries session boundaries
      (default 50, e.g. three months of hourly bars) has x-gridlines at its ticks, as other
      plots do; it had no vertical lines. boundaries=False still gives none.
    - ohlc_plot(): daily bars can take week ticks, on the weekend session boundaries (three
      months of daily bars ticks every second week); the ticks fell every few trading days,
      off the boundary lines.
    - ohlc_plot() and share_bars(): a chart with no session boundaries (a single session) keeps
      its x-gridlines; it had no vertical lines at all.

Version 0.3.7

* minor changes
    - axis tick labels default to "small" (9.2 points; were 11), and axis titles (xlabel and
      ylabel) to "medium" (11 points; were 13.2). A legend passed as a dict
      without a fontsize defaults to "x-small" (7.6 points; was 11), as legend=True already did.
    - bar and line annotations default to "x-small" (7.6 points; were 9.2), including those on
      the charts built from them (growth, seastrend, postcovid and revision plots).

Version 0.3.6

* minor changes
    - added ohlc_plot() and ohlc_plot_finalise(): red/green candles from Open, High, Low and
      Close columns on a PeriodIndex of any frequency. Each bar takes one slot on the x-axis,
      so closed hours, weekends and holidays take no space; a light grey line marks each
      session boundary (wherever the next bar starts later than this one ends, which includes
      gaps in the data); a chart with more than max_boundaries of them (default 50, e.g.
      a year or more of daily bars) gets none. Ticks come from the bars: times within a session, then days, months
      or years, with coarser ticks on the session edges; a session's last tick that would crowd
      the next session's first is dropped. There are no x-gridlines, so every
      vertical line is a session boundary.
    - line_plot(), bar_plot() and fill_between_plot() layered on an OHLC chart with ax= place
      each point on its bar (a moving average of the closes, volume); data with periods that
      are not bars, another frequency or no PeriodIndex raises ValueError. growth_plot() and
      run_plot() refuse an OHLC chart's axes. A Period in axvline, axvspan, xlim or xticks
      lands on its bar. Charts without OHLC are unchanged.
    - added share_bars(): makes a second axes a panel on an OHLC chart's bars, with the same
      session boundaries, for an indicator under the candles (MACD, volume). Finalise the
      candle panel with axes_only=True and save from the bottom panel (filename= names it).
    - added test/test_ohlc_plot.py

Version 0.3.5 - released 21-Nov-2026 (Canberra, Australia)

* minor changes
    - intraday PeriodIndex (minute, multi-minute and hourly frequencies) gets date-like
      x-axis ticks and labels: times ("10:00") with the date at each new day, or days,
      months or years for longer spans. Points sit at their ordinals, so closed hours take
      their real time on the axis. Daily, monthly, quarterly and yearly labels are unchanged.
    - weekly PeriodIndex gets date-like x-axis ticks and labels: weeks (labelled by each
      week's start day, with the month at each new month), then months on the first week
      starting in each month, then years.
    - added test/test_intraday_ticks.py and test/test_weekly_ticks.py

Version 0.3.4 - released 04-Oct-2026 (Canberra, Australia)

* minor changes
    - keyword checking accepts an int where a float is expected (not a bool),
      e.g. ylim=(0, 1.1) no longer warns.
    - short PeriodIndex charts (bar and line) no longer gain a stray label and
      an empty slot for the period before the data: the tick range now rounds
      the x-limits inwards.
    - added test/test_int_for_float.py and test/test_bar_annual_ticks.py

Version 0.3.3 - released 02-Oct-2026 (Canberra, Australia)

* minor changes
    - default colours changed.
    - fixed test/test_scatter_plot.py

Version 0.3.2 - released 02-Oct-2026 (Canberra, Australia)

* minor changes
    - default colours changed.

Version 0.3.1 - released 02-Oct-2026 (Canberra, Australia)

* minor changes
    - default colours changed.
    - line_plot() cycles line styles from 6 series.

Version 0.3.0 - released 26-Sep-2026 (Canberra, Australia)

* major changes
    - added scatter_plot() and scatter_plot_finalise(), with the ScatterKwargs
      TypedDict. The data is a DataFrame with exactly two numeric columns (x
      first, y second); the index is not plotted, and need not be a
      PeriodIndex. A Series raises TypeError; the wrong number of columns, or
      a non-numeric column, raises ValueError. Rows with a NaN in either
      column are dropped by default (dropna=True).
    - the points default to the first colour of the mgplot palette, with
      size, alpha and marker defaults held as module constants.
    - three overlays, each taking True for the house style or a dict of
      matplotlib arguments merged over it: diagonal (the dashed y = x line,
      spanning the data already on the axes in both directions, labelled
      "45° (equal)"), fit (an OLS line of best fit across the x-range of the
      points, in their colour) and highlight_latest (the point with the
      latest index value, redrawn as a large star labelled "Latest (<index>)").
    - report_corr=True appends the correlation to the label, as
      "label (r = 0.83)", or "r = 0.83" when there is no label.
    - groups (eras in different colours, each with its own fit line) are
      drawn by repeated calls on the same ax=, then finalise_plot().
    - plot_from is accepted, so scatter_plot works with multi_start(). It
      trims a PeriodIndex or integer index; on any other index it prints a
      warning and plots all the data. plot_from=None means no trimming.
    - scatter_plot_finalise() turns the legend on by default only when
      something labelled is drawn (label, report_corr, diagonal or
      highlight_latest).

* minor changes
    - scatter_plot is registered with plot_then_finalise(), so it receives
      only its own keyword arguments.
    - added test/test_scatter_plot.py. The cases are built so that only the
      intended behaviour passes: y = 2x + 1 with unsorted x for the fit, a
      diagonal that must span the y-range as well as the x-range, a shuffled
      PeriodIndex where the last row, the maximum x and the latest period are
      three different points, and a known correlation of 0.50 as well as
      -1.00.
    - README: scatter_plot_finalise() added to the list of finalisers.
    - removed the last cast() calls, from growth_plot.py (1) and
      postcovid_plot.py (2). Each passed a subclass kwargs TypedDict
      (SeriesGrowthKwargs, PostcovidKwargs) to a function taking its parent,
      after popping the extra keys. They are now annotated assignments to the
      parent type (e.g. line_kwargs: LineKwargs = kwargs), which the type
      checkers verify, where cast() was unchecked.
    - removed the type overrides from finalisers.py, multi_plot.py and
      utilities.py. Most were redundant (two cast() calls, a file-level mypy
      disable, three type: ignore lines and two malformed "# type ignore"
      comments). Two hid real errors and were fixed: impose_legend() now sets
      legend only when it is absent, and check_clean_timeseries() trims
      leading NaN rows by position (index.get_loc then iloc) instead of
      comparing index labels. Both give identical results to before.
    - fixed 24 ruff warnings in five test files: unused fig from
      plt.subplots() renamed to _ (RUF059, 14 places), the ambiguous loop
      variable l renamed to line (E741, 4), type annotations added to
      check_ticks_span_data() (ANN001, 3), and matplotlib imported as mpl
      (ICN001, 1).
    - fixed 16 pyright errors in test/test_splat_sequences.py. Line2D
      get_xdata()/get_ydata() are typed as ArrayLike, which does not support
      len() or indexing, so the results are now wrapped in np.asarray().
    - three ruff findings in the tests are deliberate and left in place:
      TRY301 in test_chart_subdir.py (the raise inside chart_subdir() is what
      tests that the chart directory is restored after an exception) and
      PT017 twice in test_splat_sequences.py (asserting on the expected
      ValueError's message is the check).

---

Version 0.2.35 - released 25-Sep-2026 (Canberra, Australia)

* bug fix
    - line_plot() end-of-line value labels truncated rather than rounded
      when rounding=0. The label was formatted with int(y), which truncates
      toward zero, so 19.77 read "19" and -19.7 read "-19". The label now
      uses a single f"{y:.{rounding}f}" format for every rounding value, so
      rounding=0 rounds to the nearest integer (19.77 reads "20"), matching
      the docstring and the bar_plot() annotations.

* minor changes
    - added test/test_line_end_rounding.py, with rounding=0 cases that only
      correct rounding can pass (19.77, 30.92, -19.7) and a rounding=1
      regression case.
    - removed a stale "type: ignore" from line_plot.py (mypy reported it as
      unused).

---

Version 0.2.34 - released 23-Sep-2026 (Canberra, Australia)

* bug fix
    - end-of-line annotations could read out of order when some near-end
      labels fitted at their own line end and others had to be snapped to the
      right-hand edge. The snapped stack was moved as a rigid block to clear
      the labels already placed, so it could jump over them (a 0.80 label
      landing above 1.12 and 1.35) and drag unrelated labels well away from
      their lines. Now a near-end label joins the stack only when the stack
      would collide with it, and labels nothing collides with are left exactly
      where they are. Separate pile-ups are resolved as separate stacks, so one
      no longer moves another.
    - run_plot() rounded its change annotation with the numpy .round()
      method, which newer pandas type stubs report as missing (Series.sum()
      is typed as a plain float). It now uses the built-in round(), with the
      rounding digits narrowed to an int; the printed label is unchanged.

* minor changes
    - added two regression tests to test/test_annotation_collision.py: one
      reproducing the out-of-order stack, and one with two separate pile-ups
      and a clear label between them that must not move.
    - ruff: CPY001 (missing copyright notice) is now ignored project-wide, as
      the LICENSE file carries the notice; S101, PLR2004 and INP001 are
      ignored under test/.
    - fixed RUF036 (None not last in a type union, 5 places) and RUF068
      (duplicate "run_plot" in __all__) in src/.
    - fixed ruff and pyright warnings in four test files (matplotlib imported
      as mpl, itertools.pairwise, no asserts inside except blocks, typed
      helper arguments).

---

Version 0.2.33 - released 22-Aug-2026 (Canberra, Australia)

* enhancement
    - the line_plot() key annotate now takes a string as well as a flag, so a
      line can be labelled with arbitrary text (a vintage such as "26Q2", say)
      instead of its end-point value. As with color and style, a scalar string
      broadcasts to every series and a list applies per series. annotate=True
      still prints the end-point value, and False or the empty string still
      means no label. A string label is printed as given, so rounding has no
      effect on it; annotate_color still applies and remains the way to colour
      the label. String labels de-collide, honour force_right and get
      leader_lines exactly as value labels do.

---

Version 0.2.32 - released 22-Aug-2026 (Canberra, Australia)

* enhancement
    - new line_plot() key force_right (default False). When set, every
      end-of-line annotation is placed at the rightmost data point on the axes
      and stacked there, instead of first trying to stay at its own line end.
    - new line_plot() key leader_lines (default False). When set, any
      annotation that finished more than half its own height away from its
      line end is joined back to that line end by a thin leader in the line's
      colour. This covers labels displaced by an ordinary collision nudge as
      well as those snapped to the right-hand edge.

* bug fix
    - annotations snapped to the right-hand edge are now stacked in the same
      vertical order as the line ends they belong to. Previously each label
      took the nearest free slot as it was placed, and slots already taken
      were never revisited, so lines that finished close together could have
      their labels come out in a different order to the lines themselves.

---

Version 0.2.31 - released 22-Jul-2026 (Canberra, Australia)

* enhancement
    - the loc key on an annotated axvline label now chooses which flank of the
      line the label sits on, as well as which end of the plot. loc is a
      space-separated string mixing a vertical word ("auto", the default, or
      "top"/"bottom") with a side word ("left"/"right"); either may be omitted
      and the order does not matter. The side places the rotated label on the
      left or right of the line, VLINE_TEXT_OFFSET points away. An omitted side
      defaults to "right", so a bare "auto"/"top"/"bottom" - and any code
      written against 0.2.30 - behaves exactly as before. A loc naming two
      vertical words, two side words, or an unrecognised word raises, as each
      is a typo rather than a choice.
    - the default gap between a label and its line (VLINE_TEXT_OFFSET) is now
      2 points rather than 3, pulling the text in a little closer.

---

Version 0.2.30 - released 21-Jul-2026 (Canberra, Australia)

* enhancement
    - vertical lines added through the axvline keyword argument to
      finalise_plot() can now carry a text label, placed just to the right
      of the line and rotated to read bottom-to-top. Three new keys are
      recognised in an axvline dict, and are removed before the rest of the
      dict is passed to matplotlib:
        - text: the label itself. Without it, an axvline behaves exactly as
          it did before.
        - loc: where the label sits, one of "auto" (the default), "top" or
          "bottom". "auto" samples the plotted data in a narrow band around
          the line and anchors the label at whichever end has more room
          between the data and the axis limit; lines (from line plots) and
          rectangles (from bar plots) are both measured, and where nothing
          is measurable it falls back to "top".
        - text_kwargs: a dict merged into the underlying text call, which
          overrides any of the defaults - xx-small, rotated 90 degrees, and
          coloured to match the line.
      The label is anchored with x in data coordinates and y in axes
      coordinates, so it stays pinned to the top or bottom of the plot if
      the y-limits change afterwards. As axvline already accepted a sequence
      of dicts, several labelled lines can be placed in one call. Labels are
      not de-collided against each other; use an explicit loc if they crowd.
      A bad loc, a non-dict text_kwargs, or loc/text_kwargs given without any
      text all raise, as each is a typo rather than a choice.

---

Version 0.2.29 - released 30-Jun-2026 (Canberra, Australia)

* bug fix
    - finalise_plot() now accepts pandas Period values in the xlim and
      xticks keyword arguments. On a period-mapped axes (one built from a
      PeriodIndex) each Period is converted to its ordinal before being
      passed to matplotlib, mirroring the existing handling for axvline and
      axvspan; the Period's freq must match the axes' stashed freq, otherwise
      a clear ValueError is raised. Previously a Period in xlim/xticks reached
      matplotlib untranslated and raised a cryptic "ufunc 'isfinite' not
      supported" TypeError. The xlim/xticks type hints also accept int now,
      alongside float and Period.

---

Version 0.2.28 - released 20-Jun-2026 (Canberra, Australia)

* enhancement
    - end-of-line value annotations in line_plot() (and everything that
      routes through it, including growth_plot() and seastrend_plot())
      are now de-collided automatically. line_plot() registers the label
      artists on the axes and finalise_plot() spreads them once the figure
      layout is final, so the de-collision is measured against what is
      actually saved. The algorithm works in display coordinates:
        - a label that overlaps another label or a plotted line (over its
          own horizontal span) is nudged vertically by at most its own
          height to find a clear slot;
        - if that fails and the line ends within near_end (default 0.1) of
          the data width from the right edge, the label is snapped across
          to the rightmost data point and stacked vertically with the other
          end-of-axes labels;
        - if that fails for an interior label, the position with the most
          clearance is kept (overlap is accepted rather than moving the
          label off its line end);
        - line avoidance never applies to a label sitting at the last data
          point, whose text extends into the right margin.
      Added a near_end keyword to LineKwargs to tune the snap threshold.
      New module annotation_utils.py implements the resolver; new tests in
      test/test_annotation_collision.py.
    - revision_plot() (and revision_plot_finalise()) now default near_end
      to 0.0 instead of inheriting the 0.1 default, so the near-identical
      vintage labels that bunch at the right edge are no longer snapped and
      stacked against the right border. Callers can still pass near_end to
      override.
    - tweaked the default colour palettes in settings.py: the single-series
      colour is now "blue" (was "#dd0000"), and the 5-series palette uses
      "cornflowerblue" and "brown" in place of "seagreen" and "#dd0000".

---

Version 0.2.27 - released 19-Jun-2026 (Canberra, Australia)

* bug fix
    - get_color_list() in utilities.py now uses the matplotlib.colormaps
      registry (colormaps["nipy_spectral"]) instead of the removed
      matplotlib.cm.get_cmap(). cm.get_cmap was deprecated in matplotlib
      3.7 and removed in 3.9; this restored colour generation for charts
      with more series than the predefined palettes cover under
      matplotlib >= 3.9 (tested against 3.11.0)

---

Version 0.2.26 - released 5-Jun-2026 (Canberra, Australia)

* enhancement
    - added horizontal=True to bar_plot() (and bar_plot_finalise()):
      plots grouped or stacked horizontal bars with category labels on
      the y-axis and values along the x-axis. Designed for categorical
      (string-indexed) data - ranked states, industries, expenditure
      classes and the like. Bar annotations are placed at the bar ends
      (or within bars), vertically centred. Sign-aware stacking
      (negatives leftward, positives rightward) works as for vertical
      stacked bars. horizontal=True with a PeriodIndex warns and falls
      back to a vertical plot - period tick labelling is x-axis only
    - bar_plot() with a single series now accepts one colour per bar:
      if color is a sequence whose length matches the data, each bar is
      painted individually (e.g. state colours on a ranked horizontal
      bar chart). The in-bar annotation stroke effect picks the matching
      per-bar colour. Multi-series colour semantics are unchanged
    - added test/test_bar_horizontal.py covering string-index labels,
      annotations, grouped/stacked, negative stacking, the PeriodIndex
      fallback, per-bar colours, and label survival through
      finalise_plot()

---

Version 0.2.25 - released 5-Jun-2026 (Canberra, Australia)

* enhancement
    - added tick_relabel keyword argument to line_plot(), bar_plot(),
      growth_plot(), fill_between_plot() and run_plot() (and their
      *_finalise variants): a callable applied to each generated x-axis
      tick label after the contextual labellers have run (e.g. shorten
      4-digit years to 2 digits)
    - tick-label options (max_ticks, label rotation, tick_relabel) are
      now stashed on the Axes by set_labels() and honoured when
      finalise_plot() refreshes the labels before saving. Previously the
      refresh regenerated labels with hard-coded defaults (max_ticks=10,
      rotation=0), silently discarding per-plot settings
    - added register_label_options() / get_label_options() to
      axis_utils.py to support the above
    - keyword checking now validates Callable annotations (checks
      callability; previously a parameterized Callable would error)
    - added test/test_tick_relabel.py covering tick_relabel, max_ticks
      and label_rotation persistence through finalise_plot(), and
      correct-figure close behaviour
    - documented tick labelling and the multi-panel axes_only pattern
      in README.md (new "Axis Tick Labels" and "Multi-Panel Figures"
      sections)

* bug fix
    - bar_plot() applied label_rotation via plt.xticks(), which targets
      pyplot's current axes rather than the axes being plotted (wrong
      panel in multi-axes figures), and the rotation was then lost when
      finalise_plot() refreshed PeriodIndex labels. Rotation now goes
      via the stashed label options (PeriodIndex) or set_xticklabels()
      (string index)
    - finalise_plot() closed pyplot's current figure (plt.close()) rather
      than the figure belonging to the axes being finalised; it now closes
      the correct figure (walking up from a SubFigure if necessary)

---

Version 0.2.24 - released 4-Jun-2026 (Canberra, Australia)

* enhancement
    - added the chart_subdir() context manager to settings.py. It
      temporarily redirects chart output to a subdirectory of the current
      chart_dir, optionally clearing the subdirectory of image files on
      entry (clear=True), and restores the previous chart directory on
      exit, even if an exception is raised. Yields the subdirectory path.
      Useful in notebooks that group saved charts into per-topic
      subdirectories
    - added test/test_chart_subdir.py covering redirect/restore,
      exception safety, clear=True semantics and nested contexts
    - sorted __all__ in __init__.py (removed a duplicate "run_plot"
      entry), fixing a pre-existing RUF022 lint error
    - resolved all remaining mypy/pyright errors with runtime type
      narrowing (no casts): plot_latest_datapoint() in summary_plot.py
      now verifies datapoints are numeric (raising TypeError otherwise)
      before calling float(), and apply_splat_kwargs() in
      finalise_plot.py narrows dynamically-fetched kwarg values before
      passing them to _apply_splat()

---

Version 0.2.23 - released 24-Apr-2026 (Canberra, Australia)

* bug fix
    - finalise_plot() now refreshes PeriodIndex x-axis ticks after applying
      late-stage splat kwargs (axvspan, axvline). Previously, an axvspan or
      axvline that extended the view beyond the plotted data (e.g. a
      recession shade for dates before the series starts) would widen the
      xlim but leave the tick labels frozen at the original data range
    - a Period passed to axvspan/axvline now also widens the stashed period
      range, so tick labels cover the span even when matplotlib's auto-scale
      does not visibly extend the view

* enhancement
    - factored label regeneration out of set_labels() into the new
      refresh_period_labels() helper in axis_utils
    - added axes_only=True flag to finalise_plot() that suppresses all
      figure-level side effects (fig.set_size_inches, fig.tight_layout,
      fig.suptitle, header/footer fig.text, savefig, plt.show, plt.close).
      Use when finalising individual axes inside a multi-panel figure
      created with plt.subplots — the caller manages figure-level layout
      and saving themselves
    - added test_axvspan_period_widens_ticks and test_axes_only_preserves_figure
      to test/test_splat_sequences.py
    - added filename kwarg to finalise_plot() that overrides the title-derived
      stem used in the saved file's name. The override is sanitized and still
      composed with pre_tag/tag/file_type, so existing tagging behaviour is
      preserved

---

Version 0.2.22 - released 22-Apr-2026 (Canberra, Australia)

* bug fix
    - finalise_plot() now converts pandas Period values passed to axvline
      (x) and axvspan (xmin, xmax) into their integer ordinals, matching
      the ordinal-mapped x-axis used for PeriodIndex plots

* enhancement
    - axis_utils now stashes (freq, min_ordinal, max_ordinal) on any Axes
      that mgplot period-maps, via register_period_axes() / get_period_axes()
    - set_labels() registers the PeriodIndex and uses the union of the
      stashed ordinal range and the current xlim when building tick labels
    - plotting a second PeriodIndex with a different freq onto the same
      axes now raises ValueError (ordinals live in different spaces)
    - finalise_plot() raises ValueError when a Period passed to
      axvline/axvspan has a freq that does not match the axes' stashed freq;
      axes without a stash (e.g. external matplotlib axes) retain the
      trust-the-programmer behaviour and just use Period.ordinal
    - added freq-mismatch tests to test/test_splat_sequences.py

---

Version 0.2.21 - released 17-Mar-2026 (Canberra, Australia)

* enhancement
    - axhline, axvline, axhspan, axvspan in finalise_plot() now accept
      a sequence of dicts to draw multiple lines/spans in a single call,
      in addition to the existing single dict usage
    - added test/test_splat_sequences.py
    - fixed FURB110 ruff warnings (ternary if replaced with or operator)

---

Version 0.2.20 - released 25-Feb-2026 (Canberra, Australia)

* bug fix
    - fixed map_stringindex() to detect PyArrow-backed string dtypes
      (e.g. "string", "large_string[pyarrow]") in addition to legacy "object" dtype,
      using pd.api.types.is_string_dtype() instead of direct dtype comparison

---

Version 0.2.19 - released 25-Feb-2026 (Canberra, Australia)

* bug fix
    - fixed bar_plot() to handle string index values (e.g. country names)
      by mapping to integer positions and restoring labels after plotting
    - fixed label_rotation kwarg being silently ignored due to internal
      key mismatch ("xlabel_rotation" vs "label_rotation")
    - added map_stringindex() to axis_utils.py
    - added test/test_bar_string_index.py

---

Version 0.2.18 - released 08-Jan-2026 (Canberra, Australia)

* bug fix
    - fixed type specification for axhspan, axvspan, axhline, axvline kwargs
      in FinaliseKwargs to allow None values
    - removed dead code in apply_splat_kwargs()

---

Version 0.2.17 - released 22-Dec-2025 (Canberra, Australia)

* minor changes
    - added axisbelow kwarg to finalise_plot() for setting ax.set_axisbelow(True)

---

Version 0.2.16 - released 22-Dec-2025 (Canberra, Australia)

* minor changes
    - added zorder kwarg to line_plot(), bar_plot(), and fill_between_plot()
    - zorder supports sequences for per-series values in multi-series plots
    - added test/test_zorder.py

---

Version 0.2.15 - released 15-Dec-2025 (Canberra, Australia)

* minor changes
    - added suptitle kwarg to finalise_plot() for setting fig.suptitle()
    - suptitle takes priority over title for save-to filename if present

---

Version 0.2.14 - released 10-Dec-2025 (Canberra, Australia)

* bug fix
    - fixed x-axis ticks not spanning full data range when plotting multiple
      series with different time spans on the same axes
    - added test/test_multi_series_ticks.py

---

Version 0.2.13 - released 06-Dec-2025 (Canberra, Australia)

* minor changes
    - added fill_between_plot() function wrapping matplotlib's fill_between
    - added fill_between_plot_finalise() convenience function
    - added FillBetweenKwargs TypedDict

---

Version 0.2.12 - released 26-Jul-2025 (Canberra, Australia)

* minor changes
    - version bump to 0.2.12
    - added label_rotation parameter to BarKwargs for controlling x-axis label rotation
    - documentation updates

---

Version 0.2.11 - released 20-Jul-2025 (Canberra, Australia)

* minor changes
    - version bump to 0.2.101
    - updates to postcovid_plot.py (further gnarly edge cases fixed)

---
Version 0.2.10 - released 20-Jul-2025 (Canberra, Australia)

* minor changes
    - version bump to 0.2.10
    - updates to postcovid_plot.py
    - documentation updates

---

Version 0.2.9 - released 19-Jul-2025 (Canberra, Australia)

* minor changes
    - renamed build-test.sh to build-all.sh
    - version bump to 0.2.9
    - minor code refactoring in postcovid_plot.py

---

Version 0.2.8 - released 18-Jul-2025 (Canberra, Australia)

* minor changes
    - added lint-all.sh script
    - refinements to utilities.py
    - minor code improvements in bar_plot.py, line_plot.py, and finalisers.py
    - documentation updates

---

Version 0.2.7 - released 17-Jul-2025 (Canberra, Australia)

* major changes
    - intensive code linting across all modules
    - significant refactoring in finalisers.py, multi_plot.py, and other core modules
    - improved code quality and consistency
    - documentation regenerated

---

Version 0.2.6 - released 15-Jul-2025 (Canberra, Australia)

* minor changes
    - fixed a glitch where an axhspan was not appearing
      in nthe legend.

---

Version 0.2.5 - released 22-Jun-2025 (Canberra, Australia)

* minor changes
    - Fixed the xlabel thing in finalise_plot().
    - Changed from using Series.plot() to Axes.plot(),
      in line_plot() to avoid pandas setting the 
      xlabel/ylabel
    - fixed a labelling error in summary_plot()
    - removed an imposed-legend from run_plot_finalise()
    - added the capacity to label the runs in the run_plot() legend.
    - small number of consequential changes.

---

Version 0.2.4 - released 21-Jun-2025 (Canberra, Australia)

* minor changes
    - Implemented more aggressive code linting in ruff.
      with all but a handful of ruff linting rules
      activated (see pyproject.toml and lint-all.sh)
    - retired pylint and black

---

Version 0.2.1 - released 19-Jun-2025 (Canberra Australia)

* minor changes
    - changed linting regime - resulted in numerous minor 
      changes.
    - other minor changes

---

Version 0.2.0 - released 18-Jun-2025 (Canberra Australia)

* minor changes
    - fixed a glitch with the scaled summary plot

---

Version 0.2.0a2 - released 18-Jun-2025 (Canberra Australia)

* major changes
    - rewrote dynamic type-checking, to leverage static type 
      definitions
    - enhanced static type information for kwargs in most cases
    - moved test code into a separate directory
    - unresolved issue with scaled z-score charts

---

Version 0.1.13 - released 15-Jun-2025 (Canberra Australia)

* major changes
    - changed xticks for PeriodIndex in line_plot, to do the 
      same as bar_plot().
    - Now all PeriodIndex charts should use this approach to
      the x-axis.

---
Version 0.1.12 - released 14-Jun-2025 (Canberra Australia)

* minor changes
    - chnaged default_rounding() to apply for negative numbers

---

Version 0.1.11 - released 11-Jun-2025 (Canberra Australia)

* minor changes
     - refinements to the build code.

---

Version 0.1.10 - released 11-Jun-2025 (Canberra, Australia)

* minor changes
     - refined transition argument checking.

---

Version 0.1.9 - released 11-Jun-2025 (Canberra, Australia)

* minor changes
     - added some limited type checking through the argument
       transitions in growth_plot(), although most of the
       code is in the kw_type_checking module.

---

Version 0.1.9 - released 10-Jun-2025 (Canberra, Australia)

* minor changes
     - code linting

---

Version 0.1.8 - released 10-Jun-2025 (Canberra, Australia)

* major changes
     - standardised keyword argument names (in a separate module).
     - provided abbreviations for some keyword argument names.
     - removed legend keyword argument from data plotting functions 
       (ie. it is only implemented by finalise_plot())

---

Version 0.1.7 - released 06-Jun-2025 (Canberra, Australia)

* major changes
     - reworked growth_plot so that it used the line_plot()
       and bar_plot() functions. 

---

Version 0.1.6 - released 03-Jun-2025 (Canberra, Australia)

* minor changes
     - sorted the three remaining pylint issues with the 
       kw_type_checking module. Also improved error
       messages in the same module. 

---

Version 0.1.5 - released 02-Jun-2025 (Canberra, Australia)

* minor changes
     - minor changes to pyproject.toml and build-test.sh

---

Version 0.1.4 - released 01-Jun-2025 (Canberra, Australia)

* minor changes
     - changed the build-system
     - added dynamic version numbering to __init__.py
     - reworked annotations in the growth_plot.py module
       and the utilities module,
     - reworked kwargs validation in plot_then_finalise() 
     - typo in kw_type_checking.py
     - tightened up function chaining in the multi-plot modules
     - moved some default arguments from the finalisers module
       to the line_plot module.
     
---

Version 0.1.3 - released 31-May-2025 (Canberra, Australia)

* minor changes
     - changed defaults for postcovid_plot() to annotate series
     - changed line_plot() to bail early if nothing to plot
     - added a test to ignore empty axes objects in finalise_plot()
     - reduced the text size for runs in run_plot()
     - added "legend" to line_plot() and the growth plots.
     - if the plot function and the finalise_plot() function have
       kwargs in common, they will be handled by plot() and not
       sent to finalise plot (done by plot_then_finalise())
---

Version 0.1.2 - released 30-May-2025 (Canberra, Australia)

* minor changes
     - fixed an incorrect typing-gate in run_plot()
     - removed repeated version code in __init__.py
     - added "numpy-typing" to pyproject.toml
     - added a warning if ylabel set in series_growth_plot_finalise()
     - added legend=True default argument to raw_growth_plot()
---

Version 0.1.1 - released 29-May-2025 (Canberra, Australia)

* minor changes
     - added additional documentation
     - disclosed additional variables in the API
     - standardised the naming of the internal ExpectedTypeDicts
---

Version 0.1.0 - released 28-May-2025 (Canberra, Australia)

---
