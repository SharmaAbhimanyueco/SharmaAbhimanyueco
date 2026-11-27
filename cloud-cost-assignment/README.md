# Cloud cost estimation assignment

Two scenarios, each priced on AWS, Microsoft Azure and Google Cloud in their Mumbai-area regions. All figures are pay-as-you-go, 730 hours a month, over 12 months, with free tiers excluded.

| Deliverable | Scenario 1: Smart-farming IoT | Scenario 2: Self-managed vs managed MySQL |
| --- | --- | --- |
| Analytical report (2–4 pages) | [Smart-Farming IoT: Cloud Cost Analysis Report](https://claude.ai/artifact/66wJqJd38tHpWmMtR6U7Ck) | [Self-Managed vs Managed MySQL: Cloud Cost Analysis Report](https://claude.ai/artifact/LtwbYKu99xvRB3qZkJj9sw) |
| Cloud cost summary table | Section 3 of the report, and the `Cost Summary` sheet of `scenario-1-smart-farming-iot/IoT_Cloud_Cost_Workbook.xlsx` | Section 3 of the report, and the `Cost Summary` sheet of `scenario-2-mysql-self-vs-managed/MySQL_Cloud_Cost_Workbook.xlsx` |
| Reflective note | [Reflective Note: Smart-Farming IoT](https://claude.ai/artifact/1ZgKyk9SMstE4mnr1hNVPa) | [Reflective Note: Self-Managed vs Managed MySQL](https://claude.ai/artifact/HzvfF7pJiZvDQWbTXGd75M) |
| Pricing calculator files | To produce from the `Calculator Inputs` sheet (see below) | To produce from the `Calculator Inputs` sheet (see below) |

## Headline results

| Scenario | AWS | Azure | Google Cloud | Recommendation |
| --- | --- | --- | --- | --- |
| IoT, 5,000 sensors (US$/month) | 314.73 (232.87 with DynamoDB Standard-IA) | 358.39 | 221.71 (343.90 with an MQTT broker, like-for-like) | AWS IoT Core + Lambda + DynamoDB Standard-IA |
| IoT, 50,000 sensors (US$/month) | 2,828.36 (2,009.76 with Standard-IA) | 3,007.47 | 1,920.63 (2,160.20 like-for-like) | AWS |
| MySQL self-managed incl. 20 h labour (US$/month) | 1,059.09 | 1,109.45 | 1,080.96 | |
| MySQL managed HA (US$/month) | 1,675.73 | 1,035.60 | 1,487.40 | Azure Database for MySQL Flexible Server |

## Price verification

- AWS unit prices were read from the AWS Price List API (ap-south-1) on 27 November 2026.
- Google Pub/Sub and Cloud Run prices, and Google's Iowa base rates for Firestore, disks and Cloud SQL, were read from Google's pricing pages.
- Azure prices, and Google's Mumbai rates for Firestore, Compute Engine and Cloud SQL, are list prices that still need confirming. They are highlighted yellow on each workbook's `Unit Prices` sheet; change a price there and every total recalculates.

## Producing the pricing calculator files

1. Open each calculator: [AWS Pricing Calculator](https://calculator.aws/), [Azure Pricing Calculator](https://azure.microsoft.com/en-in/pricing/calculator/), [Google Cloud Pricing Calculator](https://cloud.google.com/products/calculator).
2. Enter the settings listed on the workbook's `Calculator Inputs` sheet, using the region shown.
3. Save the evidence: AWS **Export** (CSV, JSON or PDF) plus **Share** link; Azure **Export** to Excel plus **Share** link; Google **Download** (CSV or PDF) plus **Share** link.
4. If a calculator shows a different unit price, update the yellow cell on `Unit Prices`, then update the matching figures in the report.
