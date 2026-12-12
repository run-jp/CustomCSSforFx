# Baseline screenshots of the look without Nova

Screenshots for the baseline of the look without Nova (procedure 5.1). The text records are in `analysis/baseline/` on the `work` branch.

| Folder | Firefox | CustomCSSforFx | Pref |
| --- | --- | --- | --- |
| `nova-off-156` (baseline) | 156.0.1 | `firefox-156-2026-12-08` | `browser.nova.enabled=false` (the 156 release default) |
| `nova-off-161` | 161.0.1 | `firefox-161-2026-12-11` | `browser.nova.enabled=false` |

`en` and `ja`: every case of `tools/visual/cases.py`, taken with `tools/visual/shoot.py --pref browser.nova.enabled=false`. Compare with `tools/visual/compare.py --a <folder>/<lang> --b <new shots>`.
