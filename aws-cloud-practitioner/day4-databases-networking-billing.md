# Day 4: Databases, Networking, Billing & Support

**Time:** about 3 hours, including the tests · **Goal:** pick the right database, understand the basic AWS network, and collect the easy marks from billing and support (12% of the exam).

> **First:** ⚡ [Warm-up on Day 3](tests/warmup-day4.md) (8 questions, 10 min).
>
> **Priority today:** 🔴 RDS / Aurora / DynamoDB / Redshift, Multi-AZ vs Read Replica, VPC basics, Security Group vs NACL, CloudFront, Route 53, VPN vs Direct Connect, **Pricing Calculator vs Cost Explorer vs Budgets**, **support plans**. 🟡 everything else.
>
> **Lab today:** [Lab 4](hands-on-labs.md#lab-4-day-4-explore-the-network--trusted-advisor--support-plans-15-min): look at your VPC, subnets and Trusted Advisor (15 min).
>
> Suggested split: databases 40 min · networking 50 min · billing and support 50 min · quizzes 40 min.
>
> **End of module:** 🔥 [Day 4 hard test](tests/day4-hard-test.md) (15 questions, 25 min).

---

## Part A: Databases

### 4.1 Managed vs self-managed 🔴
- **Database on EC2** = you install, patch, back up and scale it all yourself.
- **Amazon RDS** = AWS does the patching, backups and failover. You just use the database.
> 🗄️ *Analogy:* running your own filing room vs paying a service that maintains the cabinets for you.

### 4.2 Which database? 🔴

| Need | Service | Tag | Analogy |
|---|---|---|---|
| Traditional **SQL** (tables), managed: MySQL, PostgreSQL, MariaDB, Oracle, SQL Server | **Amazon RDS** | 🔴 | Maintained filing cabinets |
| High-performance SQL, MySQL/PostgreSQL compatible, built by AWS | **Amazon Aurora** | 🔴 | RDS's turbo model |
| **NoSQL** key-value, **serverless**, **millisecond** speed at any scale | **Amazon DynamoDB** | 🔴 | Labeled sticky notes, millions per second |
| **Data warehouse**: analytics and reports on huge data | **Amazon Redshift** | 🔴 | Research library |
| **In-memory cache** to speed up reads | **Amazon ElastiCache** | 🟡 | Spices next to the stove |
| **Graph** (relationships: friends of friends, fraud rings) | **Amazon Neptune** | 🟡 | A map of who knows whom |
| **MongoDB-compatible** documents | **Amazon DocumentDB** | 🟡 | |
| Cassandra · time-series · ledger | Keyspaces · Timestream · QLDB (QLDB was retired in 2025) | ⚪ | |

**Extra facts that show up in harder questions:**
- **Aurora** keeps **6 copies of your data across 3 AZs** automatically. **Aurora Serverless** scales capacity up and down by itself (good for spiky or often-idle apps). **Aurora Global Database** copies data to other Regions in about a second, for fast local reads and recovery within about a minute if a Region fails.
- **DynamoDB global tables** = the same table in several Regions, and you can **read and write in every Region** (multi-active). **DAX** = an in-memory cache for DynamoDB that cuts reads to **microseconds**.
- Run a **database on EC2** only when you need full control of the OS, or an engine RDS doesn't offer. Otherwise, managed wins.

### 4.3 RDS: Multi-AZ vs Read Replicas 🔴
| | **Multi-AZ** | **Read Replicas** |
|---|---|---|
| Purpose | **High availability / failover** | **Performance**: handle more *read* traffic |
| How | Standby copy in another AZ; automatic switch if the main one fails | Read-only copies the app can query |
| Hook | "survive an AZ failure" | "too many read queries / reporting is slowing the DB" |

- **Automated backups** allow **point-in-time recovery** to any second in the retention period (up to 35 days). That's how you undo an accidental delete.
- ⚠️ **Multi-AZ is not a backup:** the standby copies every change immediately, including the mistake.

### 4.4 Database migration 🟡
**AWS DMS** moves the data (with minimal downtime) · **AWS Schema Conversion Tool (SCT)** converts the structure between different engines (e.g., Oracle → Aurora).

---

## Part B: Networking

### 4.5 Amazon VPC: your private network 🔴

> 🏘️ *Analogy:* a **VPC** is your own **gated community** inside AWS.
> - **Subnets** = streets. Each street is inside **one AZ**.
> - **Public subnet** = a street with a gate to the highway (web servers live here).
> - **Private subnet** = an inner street with no outside gate (databases live here).
> - **Internet Gateway** = the main gate to the public internet.
> - **NAT Gateway** = a one-way exit: private servers can go *out* (e.g., to download updates), but nobody can come *in*.
> - **Route table** = the street signs.

| Component | Tag |
|---|---|
| VPC, subnets (public/private), Internet Gateway | 🔴 |
| NAT Gateway, route tables | 🟡 |
| **VPC Peering** (connect 2 VPCs) · **Transit Gateway** (hub connecting many VPCs and on-prem) · **PrivateLink / VPC endpoints** (reach AWS services without the internet) · **VPC Flow Logs** (record traffic) | 🟡 |

- A **VPC** belongs to **one Region** and can have subnets in **all** of its AZs; each **subnet** sits in exactly **one AZ**.
- **VPC peering isn't transitive:** if A↔B and B↔C are peered, A still can't reach C. Peer A↔C directly, or use **Transit Gateway** as a hub.
- **Gateway VPC endpoints** let private subnets reach **S3 and DynamoDB** without the internet or a NAT gateway, at no extra cost. (Other services use **interface endpoints**, powered by PrivateLink.)

### 4.6 Security Group vs Network ACL 🔴🔴
| | **Security Group** | **Network ACL** |
|---|---|---|
| Protects | An **instance** | A **subnet** |
| Analogy | Guard at your **apartment door** | Guard at the **street gate** |
| Stateful? | **Yes**. If a request is allowed in, the reply is automatically allowed out | **No (stateless)**. Inbound and outbound must each be allowed |
| Rules | **Allow only** | **Allow and deny** |

> Hook: "block a specific IP address" → **NACL** (security groups can't deny).

**Defaults (popular trick questions):**
- A **new security group** has **no inbound** rules (nothing gets in) and **allows all outbound** traffic.
- The **default NACL** allows all traffic in and out. A **new custom NACL** denies everything until you add rules.
- NACLs are **stateless**, so replies need their own **outbound** rule. Security groups allow replies automatically.

### 4.7 Connecting your office to AWS 🔴
| | **Site-to-Site VPN** | **AWS Direct Connect** |
|---|---|---|
| Path | Encrypted tunnel **over the public internet** | **Private dedicated physical line** |
| Setup | Minutes–hours, cheap | Weeks, more expensive |
| Performance | Varies with internet | **Consistent**, high bandwidth |
| Analogy | Secret tunnel under the public highway | Your own private road |

(🟡 **Client VPN** = individual users connecting from laptops.)

### 4.8 Edge & DNS 🔴
| Service | What it does | Analogy |
|---|---|---|
| **Amazon CloudFront** | **CDN**: caches content at **edge locations** near users | Local delivery hubs |
| **Amazon Route 53** | **DNS** + domain registration + health checks + routing (latency, geolocation, failover) | Phone book that also reroutes calls if a line is down |
| **AWS Global Accelerator** 🟡 | Gives you **2 static IP addresses** and routes users over AWS's private global network to your app. Works for **TCP and UDP** (e.g., games), fails over between Regions fast, and does **no caching** | Express lane with a fixed entrance |
| **Amazon API Gateway** 🟡 | Front door for APIs (often in front of Lambda) | |

**Route 53 routing policies** 🟡
| Policy | Sends users… | Example |
|---|---|---|
| **Simple** | to one resource | A small website |
| **Weighted** | by percentages you set | 10% to a new version, 90% to the old one |
| **Latency-based** | to the Region with the lowest latency for them | A global app running in 3 Regions |
| **Failover** | to a backup when health checks fail | Active-passive disaster recovery |
| **Geolocation** | by the user's country or continent | A German site for German users |

---

## Part C: Billing & pricing (easy marks) 🔴

### 4.9 How AWS charges
Three main cost drivers: **compute**, **storage**, **data transfer OUT**.
- Data **IN** to AWS from the internet: **free**
- Data **OUT** to the internet: **paid**
- **Free to use** (you pay only for what they create): IAM, VPC, CloudFormation, Elastic Beanstalk, Auto Scaling, Organizations/consolidated billing
- **Free Tier** types: **Always free** · **12 months free** (older accounts) / **free credits** for new accounts · **short-term trials**
- **S3 costs:** storage (GB × storage class) + requests + data transfer **out**. **Lambda costs:** number of requests + run time (based on memory). Uploads into AWS are free.

### 4.10 Cost tools 🔴🔴
> 💰 *Analogy:* **Pricing Calculator** = builder's **quote** before construction · **Cost Explorer** = your **bank statement** with charts · **Budgets** = your bank's **spending alert**

| Tool | Use | Trigger words |
|---|---|---|
| **AWS Pricing Calculator** | **Estimate** costs **before** you build | "estimate", "before migrating" |
| **AWS Cost Explorer** | **Analyze/visualize past** costs; forecast | "trends", "past 6 months", "by service" |
| **AWS Budgets** | **Alert** when cost/usage crosses a threshold | "notify when", "exceeds" |
| **Cost and Usage Report** (Data Exports) 🟡 | **Most detailed** line-item billing data | "most granular" |
| **Cost allocation tags** 🟡 | Track cost by project or department | "by department" |
| **Consolidated billing** (Organizations) 🔴 | One bill for many accounts; **shared volume discounts** | "multiple accounts, one bill" |
| **Cost Anomaly Detection** 🟡 | ML flags unusual spend | "unexpected spike" |
| **Compute Optimizer** 🟡 | Right-sizing recommendations | "over-provisioned instances" |

**Billing facts behind the harder questions:**
- **Cost allocation tags** must be **activated** in the Billing console before they show up in Cost Explorer and cost reports (it can take up to 24 hours).
- **Budgets** can also track **RI and Savings Plans utilization and coverage**, and **Budgets actions** can respond automatically: apply an IAM policy or SCP, or stop EC2/RDS instances.
- **Cost Explorer** also **forecasts** your spending and **recommends** RI and Savings Plans purchases.
- In AWS Organizations, the **management account pays** the whole bill, and **RI and Savings Plans discounts are shared** across accounts by default.
- Every support plan, **even Basic**, includes help with **account and billing** questions.

---

## Part D: Support plans 🔴

> ⚠️ **Important update (researched Dec 2026):** AWS replaced its support plans at re:Invent 2025. The **new lineup** is **Basic** (free), **Business Support+**, **Enterprise Support**, and **AWS Unified Operations** (top tier). The old **Developer**, **Business** and **Enterprise On-Ramp** plans closed to new customers in December 2025 and end on **1 January 2027**.
>
> **What this means for you:** the CLF-C02 exam guide was written around the **older plans**, and exam questions usually lag behind AWS changes. **Learn the classic table below for the exam.** If you see "Business Support+" or "Unified Operations" in a question, you'll recognize them as the new tiers.

### Classic plans (what the exam is built on)
> 📞 *Analogy:* **Basic** = FAQ page only · **Developer** = email the help desk · **Business** = 24/7 hotline · **Enterprise On-Ramp** = a shared team of account managers · **Enterprise** = your own personal account manager

| | **Basic** | **Developer** | **Business** | **Enterprise On-Ramp** | **Enterprise** |
|---|---|---|---|---|---|
| Cost | Free | Low | Medium | High | Highest |
| Technical support | ❌ billing/account only | **Email, business hours** | **24/7 phone, chat, email** | 24/7 | 24/7 |
| Trusted Advisor | Core checks | Core checks | **Full** | Full | Full |
| Fastest response | — | < 12 h (system impaired) | **< 1 h** (production down) | **< 30 min** (business-critical down) | **< 15 min** (business-critical down) |
| Technical Account Manager (TAM) | ❌ | ❌ | ❌ | **Pool of TAMs** | **Designated TAM** |
| Concierge (billing experts) | ❌ | ❌ | ❌ | ✅ | ✅ |

**Exam hooks:**
- Cheapest plan with **24/7 phone** / **full Trusted Advisor** / **production-down < 1 hour** → **Business**
- **Designated TAM** / **15 minutes** → **Enterprise**
- **Pool of TAMs** / **30 minutes** → **Enterprise On-Ramp**
- Testing/experimenting, email in business hours → **Developer**

### Other places to get help 🟡
**AWS re:Post** (community Q&A) · **Knowledge Center** · **Documentation & Whitepapers** · **AWS Professional Services** and **AWS Partners** (consultants who help you build/migrate) · **AWS Marketplace** (buy third-party software) · **AWS Health Dashboard** (AWS events affecting your account) · **AWS Trust & Safety team** (report abuse such as spam from AWS IPs)

---

## 🧠 Memory hooks
- SQL → **RDS/Aurora**. NoSQL fast → **DynamoDB**. Analytics → **Redshift**. Cache → **ElastiCache**. Graph → **Neptune**.
- **Multi-AZ = availability. Read Replica = read performance.**
- VPC = gated community. Subnet = street (1 AZ). IGW = main gate. NAT = one-way exit.
- **Security Group = door, stateful, allow-only. NACL = street gate, stateless, allow + deny.**
- VPN = tunnel over the internet. Direct Connect = private road.
- CloudFront = CDN. Route 53 = DNS.
- **Calculator = quote (future). Cost Explorer = statement (past). Budgets = alert.**
- Data IN free, OUT paid.
- Business = 24/7 + 1 h + full Trusted Advisor. Enterprise = designated TAM + 15 min.
- **Multi-AZ isn't a backup** (use point-in-time recovery). Aurora = 6 copies in 3 AZs. DynamoDB global tables = writes in many Regions. DAX = microseconds.
- New security group: nothing in, everything out. Peering isn't transitive. Gateway endpoint = free private S3/DynamoDB access.
- Tags must be **activated** for billing. **Budgets actions** can stop things. The management account pays.

---

## ✅ Recall quiz

1. NoSQL database with millisecond latency at any scale? A) Redshift B) RDS C) DynamoDB D) Neptune
2. RDS feature for high availability with automatic failover? A) Multi-AZ B) ElastiCache C) Snapshots D) Read Replicas
3. Data warehouse for analytics on petabytes? A) Aurora B) Redshift C) DynamoDB D) ElastiCache
4. Dedicated private connection from on-prem to AWS? A) CloudFront B) Internet Gateway C) Direct Connect D) Site-to-Site VPN
5. Which is a DNS service? A) Global Accelerator B) API Gateway C) CloudFront D) Route 53
6. Stateless firewall at the subnet level? A) Network ACL B) WAF C) Shield D) Security Group
7. Estimate costs BEFORE deploying? A) Cost Explorer B) CUR C) Budgets D) Pricing Calculator
8. Email alert when spending exceeds $500? A) Cost Explorer B) Pricing Calculator C) Trusted Advisor D) Budgets
9. Least expensive support plan with 24/7 phone support? A) Business B) Enterprise On-Ramp C) Developer D) Basic
10. Support plan with a designated TAM? A) Enterprise B) Developer C) Enterprise On-Ramp D) Business
11. Which is generally FREE? A) Data out to the internet B) NAT Gateway C) EBS storage D) Data into AWS from the internet
12. Organizations feature that combines usage for volume discounts? A) SCPs B) Consolidated billing C) Tags D) Cost Explorer

<details>
<summary><b>Answers</b></summary>

1 C · 2 A · 3 B · 4 C · 5 D · 6 A · 7 D · 8 D · 9 A · 10 A · 11 D · 12 B. **Target: 10+/12**
</details>

---

## 🎯 Scenario round (exam-style)

**S1.** An RDS database is slowing down because the reporting team runs many heavy read-only queries during the day. What should the company do?
A) Enable Multi-AZ B) Use a bigger Internet Gateway C) Move to Amazon S3 D) Add RDS Read Replicas for the reporting queries

**S2.** A company must block all traffic from one specific malicious IP address to every instance in a subnet. What should it use?
A) A security group deny rule B) Amazon Route 53 C) AWS Shield Advanced D) A network ACL deny rule

**S3.** A company needs a consistent, high-bandwidth connection between its data center and AWS that does not travel over the public internet. It also wants an encrypted backup connection that can be set up quickly. Which TWO? (Choose TWO)
A) AWS Site-to-Site VPN B) Amazon CloudFront C) Internet Gateway D) VPC Peering E) AWS Direct Connect

**S4.** A finance manager wants to see which AWS services drove the most cost over the past 3 months, with charts. Which tool?
A) AWS Pricing Calculator B) AWS Cost Explorer C) AWS Budgets D) AWS Trusted Advisor

**S5.** A company's production system is business-critical. It needs guidance from a dedicated AWS contact who knows its environment, and a response within 15 minutes when that system is down. Which support plan (classic lineup)?
A) Developer B) Enterprise C) Enterprise On-Ramp D) Business

<details>
<summary><b>Answers + why the others are wrong</b></summary>

**S1: D.** Read Replicas take read traffic off the main database.
- A ✗ The Multi-AZ standby is for failover. In the classic setup, it doesn't serve reads.
- C ✗ S3 isn't a relational database.
- B ✗ Nonsense distractor: an Internet Gateway has no size.

**S2: D.** Only NACLs support **deny** rules, and they apply to the whole subnet.
- A ✗ Security groups are allow-only, so you can't write a deny rule.
- C ✗ Shield is for DDoS, not blocking one IP by rule.
- B ✗ Route 53 is DNS.

**S3: A, E.** Direct Connect = private, consistent line. VPN = quick, encrypted backup over the internet. (A very common real-world pairing.)
- B ✗ CDN. D ✗ connects VPC to VPC, not to on-prem. C ✗ connects a VPC to the internet.

**S4: B.** Past spending + charts = Cost Explorer.
- A ✗ estimates *future* costs. C ✗ sends alerts, it isn't for analysis. D ✗ gives optimization recommendations, not spending charts.

**S5: B.** Designated TAM + 15-minute response = Enterprise.
- D ✗ Business = 1 hour, no TAM. C ✗ On-Ramp = a *pool* of TAMs, 30 minutes. A ✗ Developer = email only.
</details>

---

## 🔥 End of module: hard test

Take the **[Day 4 hard test](tests/day4-hard-test.md)** now: 15 questions, 25 minutes, no notes. It's harder than the real exam on purpose, so don't worry if it stretches you. Log every miss in [my-mistakes.md](my-mistakes.md).

⚡ **Tomorrow:** before opening Day 5, take the **[warm-up on today's material](tests/warmup-day5.md)** (8 questions, 10 minutes).
