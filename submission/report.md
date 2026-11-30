---
title: "Self-Managed vs Managed MySQL: Cloud Cost Comparison"
subtitle: "AWS vs Microsoft Azure vs Google Cloud — Cloud Computing CIA 3"
---

**Name:** ____________________  **Register No.:** ____________  **Date:** 30 November 2026

**Summary.** On cost alone, the managed service is not worth its premium: even with 20 admin hours (₹20,000) a month counted, self-managing stays US$314–657 a month cheaper on every cloud. I still recommend **Google Cloud SQL for MySQL with high availability** at US$1,487.29 a month (₹1.38 lakh): it is the cheapest managed option, and its smaller premium buys automated failover, backups and patching.

## 1. Scenario and requirement

A software company must run one MySQL database (8 vCPU, 32 GB RAM, 1 TB SSD) either on virtual machines it manages or on a managed service. Self-managed means two VMs (primary + standby), with the team handling patching, backups and failover for about 20 hours a month at ₹1,000 an hour. Managed means Amazon RDS for MySQL, Azure Database for MySQL – Flexible Server or Cloud SQL for MySQL, each with high availability (HA). A one-time 1 TB migration over the internet is priced too.

## 2. Equivalent configurations

Every option has the same footprint: 8 vCPU and 32 GB per node, one Intel Xeon generation, 1 TiB of general-purpose SSD, a standby in a second zone and 7 days of backups.

| Component | AWS (Mumbai) | Azure (Central India) | Google Cloud (Mumbai) |
|------------------|----------------|----------------|----------------|
| Self-managed VMs (×2) | EC2 m6i.2xlarge, Linux | D8s v5, Linux | n2-standard-8, Debian/Ubuntu |
| Data disk (×2) | EBS gp3, 1,024 GB | Premium SSD v2, 1,024 GiB | Balanced PD, 1,024 GiB |
| OS disk (×2) | gp3, 32 GB | Premium SSD P4, 32 GiB | Balanced PD, 32 GiB |
| Self-managed backups | S3 Standard, 1,024 GB | Blob Hot LRS, 1,024 GB | Cloud Storage Standard, 1,024 GiB |
| Managed service | RDS for MySQL, db.m6i.2xlarge, Multi-AZ | Flexible Server, General Purpose 8 vCores, zone-redundant HA | Cloud SQL Enterprise, custom 8 vCPU / 32 GB, HA |
| Managed storage | gp3, 1,024 GB | 1,024 GB, billed for primary and standby | SSD, 1,024 GiB |
| Managed backups (1 TiB) | Free (within 100% of storage) | Free (within 100% of storage) | Billed |
| HA availability SLA | 99.95% | Up to 99.99% | 99.95% |

## 3. Assumptions, region and usage duration

- **Regions:** AWS Asia Pacific (Mumbai) ap-south-1, Azure Central India (Pune), Google Cloud Mumbai asia-south1 — chosen for data residency, low latency and rupee-based staff.
- **Usage duration:** 730 hours a month (24×7), 12-month horizon, on-demand (pay-as-you-go) list prices as of 30 Nov 2026; GST excluded.
- **Currency:** calculators price in US dollars; the labour cost and rupee totals use ₹93.00 per US$ (ECB reference rate, 27 Nov 2026).
- **Labour:** 20 h × ₹1,000 = ₹20,000 a month (US$215.05), added to the self-managed total only, as the brief requires.
- **Database engine:** MySQL 8.4 LTS everywhere, which avoids the extended-support fees charged on MySQL 8.0.
- **Backups:** 7-day retention and about 1 TiB stored, in every option.
- **Migration:** inbound data transfer is free on all three clouds, so the 1 TB copy costs US$0; it takes about 22 hours at 100 Mbps.
- **Excluded:** internet egress, application servers, cross-zone replication traffic (under US$2 a month) and support plans, as they are equal or negligible across options.

## 4. Cloud cost summary table

Self-managing is cheapest on Azure and AWS at about US$1,023 a month; Google Cloud is the cheapest managed option at US$1,487.29.

**Table 1. Cloud cost summary (US$ per month unless marked)**

| Cost line | AWS | Azure | Google Cloud |
|------------------------------------|----------|----------|----------|
| Self-managed infrastructure (2 VMs, disks, backups) | 808.05 | 807.76 | 958.19 |
| Admin labour, 20 h × ₹1,000 | 215.05 | 215.05 | 215.05 |
| **Self-managed total** | **1,023.10** | **1,022.81** | **1,173.24** |
| **Managed HA total** | **1,675.73** | **1,679.83** | **1,487.29** |
| Managed premium after labour | +652.63 | +657.02 | +314.05 |
| Self-managed, 12 months (₹ lakh) | 11.42 | 11.41 | 13.09 |
| Managed, 12 months (₹ lakh) | 18.70 | 18.75 | 16.60 |
| One-time 1 TB migration | 0 | 0 | 0 |

## 5. Cost analysis

Counting labour offsets only 25–41% of the managed premium, so managed HA pays for itself only when real admin effort reaches 49–81 hours a month, against the 20 assumed.

| Measure | AWS | Azure | Google Cloud |
|------------------------------------|----------|----------|------------|
| Managed premium over self-managed infrastructure (US$/month) | 867.68 | 872.07 | 529.10 |
| Share of premium offset by 20 h of labour | 25% | 25% | 41% |
| Break-even admin hours per month | 81 | 81 | 49 |
| Managed compute rate vs own VM rate | 2.4× | 2.4× | 1.3× per vCPU, 1.7× per GB RAM |

- **HA doubles the managed bill on every cloud.** The standby is billed in full: RDS Multi-AZ costs US$1.928 an hour against US$0.964 for a single node, and Azure and Google bill compute and storage for both nodes.
- **Google's managed markup is the smallest**, which is why Google is the dearest self-managed option but the cheapest managed one.
- **Backups:** AWS and Azure include 1 TiB of backups free; Cloud SQL bills US$98.30 a month and still comes out cheapest.
- **Commitments:** with 1-year reservations on AWS and Azure, both options fall by 25–34% and break-even drops to about 50 hours — still well above 20.
- **Migration:** US$0 on every cloud because inbound transfer is free; the real cost is about 22 hours of copy time at 100 Mbps, so a replication-based cutover keeps downtime short.
- **What the premium buys:** automated failover (60–120 seconds on Azure), point-in-time restore, vendor patching and a contractual SLA of 99.95–99.99%.

## 6. Recommendation

**Choose Google Cloud SQL for MySQL (Enterprise edition, HA) in Mumbai, and add a 1-year committed-use discount once usage is stable.**

1. **Lowest managed cost:** US$1,487.29 a month, about 11% below RDS (US$1,675.73) and Azure (US$1,679.83).
2. **Smallest premium:** US$314 a month (about ₹29,200) over self-managing on Google Cloud. Break-even sits at 49 admin hours, the closest to real effort once on-call cover, failover drills and version upgrades are counted.
3. **Risk transfer:** automated failover, point-in-time restore, vendor patching and a 99.95% SLA replace a manual runbook that depends on one person.
4. **Low lock-in:** it runs standard MySQL 8.4, so a later move to RDS or Azure is a dump and restore.

**Trade-offs:** Cloud SQL bills backups, and its 99.95% SLA is below Azure's 99.99%. If cash is the binding constraint and the team has proven MySQL operations skills, self-manage on Azure or AWS at about US$1,023 a month including labour — the cheapest option that still meets the brief.

## Sources (accessed 30 November 2026)

- AWS Price List API (EC2, RDS, S3, data transfer; ap-south-1): https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/index.json
- Azure Retail Prices API (Central India): https://prices.azure.com/api/retail/prices
- Google Cloud Pricing Calculator estimates (CSV exports attached): https://cloud.google.com/products/calculator
- Azure Database for MySQL pricing: https://azure.microsoft.com/en-us/pricing/details/mysql/flexible-server/
- Azure MySQL high availability, backup and version policy: https://learn.microsoft.com/en-us/azure/mysql/flexible-server/concepts-high-availability
- Amazon RDS SLA: https://aws.amazon.com/rds/sla/ ; Cloud SQL SLA: https://cloud.google.com/sql/sla
- USD/INR reference rate (ECB via Frankfurter): https://api.frankfurter.dev/v1/latest?from=USD&to=INR

```{=openxml}
<w:p><w:r><w:br w:type="page"/></w:r></w:p>
```

# Reflective Note on Cloud Decision-Making

## Why I chose what I chose

I built every option to the same footprint, so the gap between clouds reflects price and how much work each provider takes over, not my own choices.

| Decision | What I selected | Why I chose it |
|----------|----------------------|------------------------------------|
| Region | AWS Mumbai, Azure Central India (Pune), Google Cloud Mumbai | Users, staff and the rupee labour cost are in India. Indian regions keep data in the country and latency low, and each offers managed MySQL with HA. |
| Compute | 8 vCPU / 32 GB on one Intel Xeon generation: m6i.2xlarge, D8s v5, n2-standard-8; managed: db.m6i.2xlarge, General Purpose 8 vCores, Cloud SQL custom 8 vCPU / 32 GB | It matches the brief exactly. Keeping one processor generation stops a cheaper AMD or Arm chip on one cloud from skewing the result. |
| Storage | 1 TiB SSD per database node; each VM also gets a 32 GiB OS disk | 1 TiB is the stated database size. I used each cloud's general-purpose SSD (gp3, Premium SSD v2, balanced PD), not provisioned-IOPS tiers, because the brief sets no extreme I/O need. |
| High availability | Primary plus standby in two zones, in both options | The brief asks for a standby and for HA. All three managed services bill a full standby, so two VMs is the like-for-like match. |
| Backups | 7-day retention, about 1 TiB everywhere | The same recovery window in every option. AWS and Azure include this backup storage free; Cloud SQL bills it (US$98.30 a month), so I kept that cost in. Self-managed backups use standard object storage, because cooler tiers charge a 30-day minimum. |
| Pricing model | On-demand, 730 h a month, 12-month horizon, MySQL 8.4 LTS | Sizing is unproven right after a migration, so a commitment would be premature. MySQL 8.4 avoids extended-support fees on 8.0 (the RDS price list shows US$0.114 per vCPU-hour; Azure starts charging on 1 Feb 2027). |
| Migration | One-time 1 TB copy over the internet, priced at US$0 | Inbound data transfer is free on all three clouds. The real cost is time: about 22 hours at 100 Mbps. |
| Labour | 20 h × ₹1,000 = ₹20,000 a month, self-managed only, at ₹93.00 per US$ = US$215.05 | The brief says to add it to the self-managed total. Routine DBA work such as query tuning exists in both options, so it cancels out. |
| Left out | Internet egress, application servers, cross-zone replication traffic, GST | Each is the same in both options, or under US$2 a month, so none would change the decision. |

## What this taught me

Matching resources was harder than reading prices. A fair comparison needed the same CPU generation, disk class, HA layout and backup window; otherwise the cheapest cloud is simply the one where I specified the least.

Counting people's time narrowed the gap but did not close it. The ₹20,000 of admin time offsets only 25–41% of the managed premium, so the managed service pays for itself only above 49 admin hours a month on Google Cloud and 81 on AWS or Azure.

So my choice of Cloud SQL rests on risk, not on the bill. About ₹29,200 a month more than self-managing on Google Cloud (₹43,200 more than the cheapest self-managed option) buys automated failover, point-in-time restore and provider patching, and ends the dependence on one person at 3 a.m. If cash were the only constraint, I would self-manage on Azure or AWS at about US$1,023 a month.

```{=openxml}
<w:p><w:r><w:br w:type="page"/></w:r></w:p>
```

# Appendix: Pricing Calculator Inputs

Google Cloud's two estimates were built in the Google Cloud Pricing Calculator and exported as CSV (attached). AWS and Azure figures use the providers' official price-list rates; the inputs below reproduce them in the AWS Pricing Calculator and the Azure Pricing Calculator.

| Estimate | Calculator service | Inputs | US$/month |
|----------|----------|------------------------------------|--------|
| AWS self-managed | Amazon EC2 | Asia Pacific (Mumbai); Linux; 2 × m6i.2xlarge; 730 h; On-Demand; EBS gp3 32 GB each | 595.68 |
| | Amazon EBS | gp3; 2 × 1,024 GB; 3,000 IOPS; 125 MB/s | 186.78 |
| | Amazon S3 | S3 Standard; 1,024 GB | 25.60 |
| | **Total** | | **808.05** |
| AWS managed | Amazon RDS for MySQL | Mumbai; 1 × db.m6i.2xlarge; Multi-AZ; On-Demand; gp3 1,024 GB; RDS Proxy, Database Insights, Extended Support: No; extra backup 0 GB | **1,675.73** |
| Azure self-managed | Virtual Machines | Central India; Linux (Ubuntu); D8s v5; 2 VMs × 730 h; pay as you go; OS disk Premium SSD P4 per VM | 600.40 |
| | Managed Disks | Premium SSD v2; LRS; 2 × 1,024 GiB; 3,000 IOPS; 125 MB/s | 186.88 |
| | Storage Accounts | Block Blob; GPv2; Hot; LRS; 1,024 GB | 20.48 |
| | **Total** | | **807.76** |
| Azure managed | Azure Database for MySQL | Flexible Server; Central India; General Purpose 8 vCores; zone-redundant HA; storage 1,024 GB; backups within free 100% (+ US$4.10 HA IOPS) | **1,679.83** |
| Google self-managed | Compute Engine | Mumbai; 2 × n2-standard-8; 730 h; free OS; boot disk 32 GiB; no CUD | 688.88 |
| | Persistent Disk | Zonal balanced PD 2,048 GiB | 245.76 |
| | Cloud Storage | Region Mumbai; Standard; 1,024 GiB | 23.55 |
| | **Total** | | **958.19** |
| Google managed | Cloud SQL | MySQL; Mumbai; Enterprise; custom 8 vCPU / 32 GiB; HA on; SSD 1,024 GiB; backup 1,024 GiB; no CUD | **1,487.29** |

```{=openxml}
<w:p><w:r><w:br w:type="page"/></w:r></w:p>
```

# Appendix B: Evidence Screenshots

![](fig1.png){width=14cm}

**Figure 1. Google Cloud Pricing Calculator, managed option: Cloud SQL for MySQL, Enterprise edition, HA, Mumbai (asia-south1), custom 8 vCPU / 32 GiB, 1,024 GiB SSD, 1,024 GiB backups — US$1,487.29 per month.**

```{=openxml}
<w:p><w:r><w:br w:type="page"/></w:r></w:p>
```

![](fig2.png){width=16cm}

**Figure 2. Google Cloud Pricing Calculator, self-managed option: Compute Engine 2 × n2-standard-8, 2 × 1 TiB balanced persistent disk and 1 TiB Cloud Storage, Mumbai — US$958.19 per month.**

```{=openxml}
<w:p><w:r><w:br w:type="page"/></w:r></w:p>
```

![](fig3.png){width=17cm}

**Figure 3. AWS Price List API, Asia Pacific (Mumbai): the On-Demand unit prices used for EC2, EBS, S3, data transfer and RDS for MySQL.**

![](fig4.png){width=17cm}

**Figure 4. Azure Retail Prices API, Central India: the pay-as-you-go unit prices used for Virtual Machines, Managed Disks, Blob Storage and Azure Database for MySQL – Flexible Server.**
