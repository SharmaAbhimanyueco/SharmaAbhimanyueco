# CIA 3: Self-managed vs managed MySQL cloud cost comparison

This is the Cloud Computing CIA 3 report. It compares two ways of running one MySQL database
(8 vCPU, 32 GB RAM, 1 TB SSD) on AWS, Microsoft Azure and Google Cloud:

- **Self-managed:** two virtual machines, with the team doing the admin work.
- **Managed:** the provider's high-availability MySQL service.

It recommends Google Cloud SQL for MySQL with high availability, at US$1,487.29 a month.

| Path | What it is |
|---|---|
| [`submission/CIA3_Cloud_Cost_Report.pdf`](submission/CIA3_Cloud_Cost_Report.pdf) | The submitted report. A Word copy (`.docx`) sits next to it. |
| [`submission/report.md`](submission/report.md) | The report's text in Markdown |
| `submission/fig1.png`, `fig2.png` | Screenshots of the Google Cloud Pricing Calculator for the managed and self-managed options |
| `submission/fig3.png`, `fig4.png` | The AWS and Azure unit prices used in the report. They are screenshots of `aws_ev.html` and `az_ev.html`. |
| `submission/shot.js` | Takes the screenshots for `fig3.png` and `fig4.png` |
| `submission/style.py` | Sets the fonts, margins and table style of the Word file |
| [`calculator-files/`](calculator-files) | The two Google Cloud Pricing Calculator estimates, as CSV exports and screenshots |

Until December 2026 these files were on the branch `ccr-7f430001-8zzajs`, in the folders
`cia3-calculator-files/` and `submission/` at the root of the repository.
