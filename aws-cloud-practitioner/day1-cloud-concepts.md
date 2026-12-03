# Day 1: Cloud Concepts (24% of exam)

**Time:** 2.5–3 hours, including the tests · **Goal:** understand *why* the cloud exists and how AWS is built physically.

> **Before you start:** have you done [day0-it-basics.md](day0-it-basics.md)? If not, do it first (45 min).
>
> **Priority today:** 🔴 sections 1.2 (6 advantages), 1.3 (Regions/AZs), 1.4 (Well-Architected pillars and their design principles), 1.6 (7 Rs and migration tools). 🟡 sections 1.5 (CAF: the 6 perspectives, with an example capability for each) and 1.7 (cloud economics).
>
> **Lab today:** [Lab 1](hands-on-labs.md#lab-1-day-1-account--budget-alert--look-around-20-min): account + budget alert (20 min).
>
> **End of module:** 🔥 [Day 1 hard test](tests/day1-hard-test.md) (15 questions, 25 min). Tomorrow starts with a ⚡ 10-minute warm-up on today's material.

---

## 1.1 What is cloud computing?

**On-demand delivery of IT resources over the internet with pay-as-you-go pricing.**

### Deployment models
| Model | Meaning | Example |
|---|---|---|
| **Cloud** (cloud-native) | Everything runs in the cloud | A startup running fully on AWS |
| **On-premises** (private cloud) | Your own data center, using virtualization | A bank's own servers |
| **Hybrid** | Cloud and on-premises connected | Legacy app on-prem + new apps on AWS |

### Service models (who manages what)
| Model | You manage | AWS example |
|---|---|---|
| **IaaS**: Infrastructure | OS, apps, data | EC2 |
| **PaaS**: Platform | Just your app and data | Elastic Beanstalk, RDS |
| **SaaS**: Software | Nothing, you just use it | Amazon WorkMail, Gmail-style apps |

> 🍕 **Pizza analogy:** IaaS = buy ingredients and cook at home. PaaS = take-and-bake pizza. SaaS = eat at the restaurant.

---

## 1.2 The 6 advantages of cloud computing ⭐ (frequently tested)

1. **Trade fixed (capital) expense for variable expense**: CapEx → OpEx. Pay only for what you use.
2. **Benefit from massive economies of scale**: AWS buys in huge volume, so prices are lower.
3. **Stop guessing capacity**: scale up or down as needed. No more over- or under-provisioning.
4. **Increase speed and agility**: new resources in minutes, not weeks.
5. **Stop spending money running and maintaining data centers**: focus on your business instead.
6. **Go global in minutes**: deploy to many Regions with a few clicks.

### Key cloud vocabulary
| Term | Meaning |
|---|---|
| **Elasticity** | Automatically scale **out and in** with demand (e.g., Auto Scaling) |
| **Scalability** | Ability to handle growth (vertical = bigger machine, horizontal = more machines) |
| **High availability** | System stays up even if parts fail (use multiple AZs) |
| **Fault tolerance** | Keeps working with *zero* interruption when a component fails |
| **Agility** | Fast experimentation; low cost of failure |
| **Durability** | Data won't be lost (S3 = 99.999999999%, "11 nines") |

---

## 1.3 AWS Global Infrastructure ⭐

| Component | What it is | Remember |
|---|---|---|
| **Region** | A geographic area (e.g., `ap-south-1` Mumbai) | Fully independent. Data **doesn't leave a Region** unless you move it |
| **Availability Zone (AZ)** | 1+ discrete data centers within a Region, with separate power and networking | Each Region has **3+ AZs**. Use multiple AZs for **high availability** |
| **Edge Location** | Cache site close to users | Used by **CloudFront** (CDN) and **Route 53** |
| **Local Zones** | AWS compute close to big cities | Ultra-low latency for a metro area |
| **Wavelength Zones** | AWS inside 5G telecom networks | Mobile/5G low latency |
| **AWS Outposts** | AWS hardware **in your own data center** | Hybrid; on-prem with AWS APIs |

### How to choose a Region (4 factors)
1. **Compliance**: data residency laws (e.g., data must stay in India)
2. **Proximity / latency**: close to your customers
3. **Service availability**: not every service is in every Region
4. **Pricing**: prices vary by Region

---

## 1.4 AWS Well-Architected Framework: the 6 pillars ⭐

Mnemonic: **"CROPS + S"**, or **"Old Squirrels Really Prefer Collecting Seeds"**

| Pillar | One-liner | Keywords in questions |
|---|---|---|
| **O**perational Excellence | Run and monitor systems; improve continuously | Infrastructure as code, small frequent changes, learn from failure |
| **S**ecurity | Protect data and systems | Least privilege, encryption, traceability |
| **R**eliability | Recover from failure; meet demand | Multi-AZ, auto-recovery, backups, test recovery |
| **P**erformance Efficiency | Use resources efficiently | Right instance type, serverless, go global |
| **C**ost Optimization | Avoid unnecessary cost | Pay for what you use, measure efficiency |
| **S**ustainability | Minimize environmental impact | Reduce energy, maximize utilization |

The **AWS Well-Architected Tool** (free, in the console) reviews your workloads against these pillars.

### Design principles to recognize 🟡
Harder questions quote a design principle and ask which pillar it belongs to.

| Pillar | Design principles |
|---|---|
| **Operational Excellence** | Perform operations as code · make frequent, small, reversible changes · anticipate failure · learn from all operational failures |
| **Security** | Implement a strong identity foundation · maintain traceability · apply security at all layers · protect data in transit and at rest · keep people away from data |
| **Reliability** | Automatically recover from failure · test recovery procedures · scale horizontally · **stop guessing capacity** · manage change through automation |
| **Performance Efficiency** | Democratize advanced technologies · **go global in minutes** · use serverless architectures · experiment more often |
| **Cost Optimization** | Adopt a consumption model · measure overall efficiency · stop spending money on undifferentiated heavy lifting · analyze and attribute expenditure |
| **Sustainability** | Understand your impact · maximize utilization · use managed services · adopt new, more efficient hardware and software |

> ⚠️ **Traps:** "Stop guessing capacity" is a cloud *advantage* (1.2) **and** a *Reliability* design principle. "Go global in minutes" is an advantage **and** a *Performance Efficiency* principle. "Use serverless architectures" often saves money, but it's listed under *Performance Efficiency*, not Cost Optimization.

---

## 1.5 AWS Cloud Adoption Framework (CAF): 6 perspectives

**Business-side:** **Business**, **People**, **Governance**
**Technical-side:** **Platform**, **Security**, **Operations**

> Hook: "**B**ig **P**eople **G**overn; **P**latforms **S**ecure **O**perations."

- **Business** = strategy, portfolio and product management: making sure cloud spending drives business outcomes
- **People** = training, culture, organization design ("staff need new skills")
- **Governance** = cloud financial management (spend), benefits management, risk management, program and project management
- **Platform** = platform architecture and engineering, CI/CD: building the cloud environment
- **Security** = identity and access, threat detection, data protection, security incident response
- **Operations** = observability (monitoring), incident and problem management, patch management: running workloads day to day

> ⚠️ **Trap:** Business decides *why and what* to move (strategy, portfolio). Governance keeps it *under control* (spend, benefits, risk).

CAF **transformation domains**: Technology, Process, Organization, Product.
CAF phases: **Envision → Align → Launch → Scale**.

---

## 1.6 Migration: the 7 Rs ⭐

| Strategy | Nickname | Meaning |
|---|---|---|
| **Rehost** | Lift and shift | Move as-is to EC2 |
| **Replatform** | Lift, tinker and shift | Small optimizations (e.g., move DB to RDS) |
| **Refactor / Re-architect** | | Rewrite for cloud-native (e.g., serverless) |
| **Repurchase** | Drop and shop | Switch to a SaaS product |
| **Retire** | | Turn it off |
| **Retain** | | Keep on-prem for now |
| **Relocate** | | Move VMware workloads to VMware Cloud on AWS |

### Migration tools
- **AWS Application Discovery Service**: collects data about your on-premises servers (utilization, dependencies) to plan a migration
- **Migration Evaluator**: builds a business case, projecting AWS costs from your current servers' real usage
- **AWS Migration Hub**: track migrations in one place
- **AWS Application Migration Service (MGN)**: lift-and-shift servers
- **AWS Database Migration Service (DMS)**: migrate databases with minimal downtime
- **AWS Schema Conversion Tool (SCT)**: convert DB schema (e.g., Oracle → Aurora)
- **AWS Snowball Edge** (Snow Family): rugged devices AWS ships to you to move **tens of TBs per device** offline when the network is too slow (it can also run compute at remote sites). For bigger moves, use several devices.
- **AWS DataSync**: online data transfer to AWS storage

> ⚠️ **Real world vs exam:** AWS retires migration tools faster than the exam changes.
> - **Snow Family:** Snowcone was discontinued in November 2024, Snowmobile is retired, and Snowball Edge closed to new customers in November 2025 (AWS now suggests DataSync or AWS Data Transfer Terminal). On the exam, **"huge data + slow network + deadline" → Snowball Edge.**
> - **Migration Hub** (November 2025) and **Application Discovery Service** are closed to new customers, and AWS now points them to **AWS Transform**. The exam still uses the older names.

---

## 1.7 Cloud economics 🟡

| Idea | What it means | Exam trigger words |
|---|---|---|
| **Fixed vs variable costs** | On-premises = big up-front purchases (CapEx). Cloud = pay as you go (OpEx) | "no up-front investment" |
| **Total cost of ownership (TCO)** | Compare *all* the costs: servers **plus** power, cooling, floor space, staff time and hardware refreshes. Moving to AWS removes the data center costs | "power, cooling, real estate" |
| **Licensing: BYOL vs license-included** | **BYOL** = bring licenses you already own (Dedicated Hosts help with per-socket/per-core licenses). **License-included** = the license cost is built into the hourly price | "existing licenses" |
| **Right-sizing** | Pick the smallest instance type that does the job, and resize when usage changes | "over-provisioned", "low CPU use" |
| **Managed services** | AWS does the patching, backups and scaling, so your staff spend less time on them (lower TCO) | "reduce operational overhead" |

> Hook: TCO is the **whole iceberg**, not just the server price you can see.

---

## 🧠 Memory hooks (re-read before bed)
- 6 advantages: **variable expense, economies of scale, stop guessing capacity, speed/agility, no data centers, global in minutes**
- Region → AZs (3+) → data centers. Edge Locations = CloudFront.
- High availability = **multiple AZs**. Disaster recovery = **multiple Regions**.
- WAF pillars: **Ops, Security, Reliability, Performance, Cost, Sustainability**
- 7 Rs: Rehost, Replatform, Refactor, Repurchase, Retire, Retain, Relocate
- Pillar traps: **stop guessing capacity → Reliability** · **go global in minutes / use serverless → Performance Efficiency** · **consumption model → Cost Optimization**
- Migration tools: **Discovery Service** (what do we have?) → **Migration Evaluator** (business case) → **Application Migration Service** (move it) → **Migration Hub** (track it)
- TCO = the whole iceberg: power, cooling, space and staff, not just servers

---

## ✅ Self-check quiz (answers at bottom, no peeking)

1. Which advantage of cloud lets a company avoid buying servers for peak holiday traffic that sit idle the rest of the year?
   A) Economies of scale B) Go global in minutes C) Increase speed and agility D) Stop guessing capacity
2. A company must keep customer data inside Germany. What is the MOST important factor in choosing a Region?
   A) Pricing B) Service availability C) Compliance / data sovereignty D) Latency
3. What is an Availability Zone?
   A) An on-prem AWS rack B) A content cache location C) One or more discrete data centers in a Region D) A geographic area containing Regions
4. Which service uses Edge Locations to deliver content with low latency?
   A) Amazon EC2 B) Amazon CloudFront C) AWS Outposts D) Amazon S3
5. Which Well-Architected pillar focuses on the ability to recover from failures?
   A) Operational Excellence B) Security C) Performance Efficiency D) Reliability
6. Moving an app to EC2 without changes is called:
   A) Repurchase B) Refactor C) Replatform D) Rehost
7. Replacing an on-prem CRM with a SaaS CRM is:
   A) Retain B) Relocate C) Retire D) Repurchase
8. Which CAF perspective deals with staff training and organizational change?
   A) Business B) Governance C) Operations D) People
9. A company needs to transfer 60 TB from a site with slow internet. Best choice?
   A) Amazon S3 Transfer Acceleration B) AWS Snowball Edge C) AWS DataSync D) AWS DMS
10. Which service runs AWS infrastructure in a customer's own data center?
    A) Local Zones B) Wavelength C) AWS Outposts D) Edge Locations
11. Paying only for compute when you use it, instead of buying servers upfront, describes:
    A) Economies of scale B) Elasticity C) Trade fixed expense for variable expense D) Agility
12. Which Well-Architected pillar is about minimizing environmental impact?
    A) Performance Efficiency B) Reliability C) Cost Optimization D) Sustainability

<details>
<summary><b>Answers (click to reveal)</b></summary>

1. **D**: you no longer pre-buy for peak
2. **C**: legal requirement beats everything
3. **C**
4. **B**
5. **D**
6. **D**: lift and shift
7. **D**: drop and shop
8. **D**
9. **B**: offline physical transfer for large data over slow links
10. **C**
11. **C**
12. **D**

**Score 10+/12?** Great, move on. **Below 9?** Re-read sections 1.2, 1.4 and 1.6.
</details>

---

## 🎯 Scenario round (exam-style: two answers often look right)

Questions on the real exam look like these. Read each explanation, **including why the wrong options are wrong**. That's where most of the learning is.

**S1.** An online store's traffic jumps 10× during a 2-day sale, then drops back. On-premises, it bought enough servers for the peak, and they sat idle the rest of the year. Which TWO cloud advantages best solve this? (Choose TWO)
A) Benefit from massive economies of scale B) Trade fixed expense for variable expense C) Stop guessing capacity D) Increased durability E) Go global in minutes

**S2.** A company runs its app in a single Availability Zone. A power failure in that AZ took the app down for 3 hours. What is the MOST cost-effective way to stay available next time?
A) Deploy across multiple AZs in the same Region B) Put Amazon CloudFront in front of the app C) Move to a larger EC2 instance D) Deploy a full copy in a second Region

**S3.** A company's lawyers say customer data must stay in India. Most of its users are in Singapore. Which Region should it use?
A) Singapore, for the lowest latency B) Mumbai, because compliance requirements come first C) Any Region, as long as the data is encrypted D) Use CloudFront only, with no Region

**S4.** A company moves its app to EC2 unchanged, but moves its self-managed MySQL database to Amazon RDS to reduce admin work. Which migration strategy is this?
A) Repurchase B) Rehost C) Refactor D) Replatform

**S5.** Architects want a free way to review a workload by answering questions about its design against the six AWS best-practice pillars. Which should they use?
A) AWS Well-Architected Tool B) AWS Config C) AWS Cloud Adoption Framework D) AWS Trusted Advisor

<details>
<summary><b>Answers + why the others are wrong</b></summary>

**S1: B, C.** You stop pre-buying for the peak (C) and pay only for what you use (B).
- E ✗ is about deploying in many geographic Regions, not about traffic spikes.
- A ✗ explains why AWS prices are *low*, not why you can match capacity to demand.
- D ✗ isn't one of the 6 advantages, and durability is about not losing data.

**S2: A.** Multiple AZs = high availability within a Region, at the lowest cost.
- D ✗ works, but multi-Region is for *disaster recovery* and costs much more.
- C ✗ is still one AZ. A bigger server in the same building fails the same way.
- B ✗ CloudFront caches content; it doesn't keep your application servers running.

**S3: B.** Legal/compliance requirements override latency every time.
- A ✗ breaks the law.
- C ✗ Encryption doesn't change *where* the data physically lives.
- D ✗ CloudFront still needs an origin Region, and it doesn't solve data residency.

**S4: D.** Small optimization (self-managed DB → managed RDS) without rewriting = Replatform ("lift, tinker and shift").
- B ✗ Rehost would move the DB to EC2 as-is.
- C ✗ Refactor means re-architecting the code (e.g., to serverless).
- A ✗ Repurchase means switching to a SaaS product.

**S5: A.** The Well-Architected Tool is a free questionnaire-based review against the 6 pillars.
- D ✗ Trusted Advisor scans your *account's resources* automatically. It doesn't review architecture design through questions. (This is the classic trap.)
- C ✗ CAF is about *organizational* cloud adoption (people, governance), not reviewing a workload.
- B ✗ Config tracks resource settings against rules.
</details>

---

## 🔥 End of module: hard test

Take the **[Day 1 hard test](tests/day1-hard-test.md)** now: 15 questions, 25 minutes, no notes. It's harder than the real exam on purpose, so don't worry if it stretches you. Log every miss in [my-mistakes.md](my-mistakes.md).

⚡ **Tomorrow:** before opening Day 2, take the **[warm-up on today's material](tests/warmup-day2.md)** (8 questions, 10 minutes).
