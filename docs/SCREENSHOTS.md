# Screenshot Plan

Provide the following PNG images in this directory and update README paths.

| File | Description | Recommended Resolution |
|------|-------------|------------------------|
| ui_home.png | Home screen with claim input and API key sidebar | 1600x900 |
| ui_verdict.png | Verdict view showing truth score, evidence list, bias radar | 1600x900 |
| ui_advocate_rerun.png | Devil's Advocate uncertainty trigger and second verdict | 1600x900 |
| ui_metrics.png | Metrics panel with cache hit ratio and investigations count | 1600x900 |
| ui_pdf_export.png | PDF export confirmation dialog | 1600x900 |

Alt Text Guidelines:
- ui_home.png: "Veritas home screen with claim entry form"
- ui_verdict.png: "Verdict summary with truth score and evidence sources"
- ui_advocate_rerun.png: "Adversarial re-judge loop demonstrating uncertainty handling"
- ui_metrics.png: "Operational metrics including cache hit ratio and investigation totals"
- ui_pdf_export.png: "PDF export interface for investigation report"

Capture Instructions (Manual):
1. Start app: `python -m streamlit run Home.py`.
2. Enter sample claim (e.g., "Is the Earth flat?").
3. Trigger investigation; wait for verdict.
4. Open metrics sidebar/panel; capture.
5. If Advocate reruns, capture second verdict state.
6. Use PDF export feature; capture dialog.

After capturing: rename files exactly, commit to repo, and update README image references.
