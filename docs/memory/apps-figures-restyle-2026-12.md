---
name: apps-figures-restyle-2026-12
description: "2026-12-31 interface + figure pass — tabbed apps with steel/_ui.py helpers, plots.house_style, and the Streamlit copied-option trap that crashed wootz"
metadata:
  node_type: memory
  type: project
---

* **Apps.** One tab per topic; controls live in the tab they drive (no sidebar). `steel/_ui.py` holds the shared
  pieces: `show_figure(..., fixed=True)` labels a figure that ignores the controls, `metric_with_note` keeps
  `st.metric` from truncating, `model_notes` folds the scope notes away.
* **Figures.** Every `*_figure` builder wears `@house_style`; `_finish` wraps titles and halos labels.
  No `twinx` — stack panels with `_split_panel`. `test_figure_style.py` fails on clipped or overprinted labels.
* **Trap: Streamlit returns a *copy* of the selected option.** `product is WOOTZ` was therefore false in the
  browser and true in every test: picking wootz raised `KeyError`. Compare options by value.
* **Trap: `"streamlit" not in sys.modules` is only meaningful in a clean interpreter** — xdist workers share one
  process across test files. The import guards now spawn one.

Related: [[science-corrections-2026-12]], [[consequences-app-built]], [[game-slice3-built]].
