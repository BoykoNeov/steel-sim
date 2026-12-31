"""Small presentation helpers the three Streamlit apps share (every function takes ``st`` — nothing imports it).

Kept out of the apps so the same thing looks the same in all three: a figure rendered once and re-shown as bytes,
the fold-away model notes, and the line that says when a figure does *not* follow the controls beside it.
"""
from __future__ import annotations

VIZ_HINT = "Install the figures: `pip install -e .[viz,app]`"

FIXED_EXAMPLE = "Worked example with fixed inputs — the controls above change the readouts, not this figure."


def show_figure(st, build, *, fixed: bool = False) -> None:
    """Build (or fetch the cached) figure and display it, rendered once and re-shown as bytes afterwards.

    ``build`` is called here, so a missing matplotlib becomes an install hint rather than a crash. ``fixed``
    labels a figure whose inputs are the banked demo's rather than the reader's.
    """
    try:
        figure = build()
        from steel.plots import figure_png
        png = figure_png(figure)
    except ImportError:
        st.info(VIZ_HINT)
        return
    st.image(png, width="stretch")
    if fixed:
        st.caption(FIXED_EXAMPLE)


def model_notes(st, text: str, *, label: str = "About this model, and where it stops") -> None:
    """The long-form scope notes, folded away: one click for the careful reader, one line for everyone else."""
    with st.expander(label):
        st.markdown(text)


def metric_with_note(col, label: str, text: str, sep: str = " (") -> None:
    """A metric whose readout string carries its own context: the figure goes large, the rest underneath.

    ``st.metric`` truncates anything longer than its column, so "3.6 ppm H from the ladle (limit 2 ppm)" lost
    precisely the limit that gives the number meaning. The string is split once, at ``sep``.
    """
    value, found, rest = text.partition(sep)
    col.metric(label, value.strip())
    if found:
        note = (sep + rest).strip()
        col.caption(note[1:-1] if note.startswith("(") and note.endswith(")") else note)


def statement(col, label: str, text: str) -> None:
    """A labelled readout that is a sentence, not a number — wrapped text, where a metric would cut it off."""
    col.caption(label)
    col.markdown(text)
