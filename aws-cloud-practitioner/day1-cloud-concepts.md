# Day 1: Cloud Concepts (24% of exam)

**Time:** 2–2.5 hours · **Goal:** understand *why* the cloud exists and how AWS is built physically.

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

---

## 1.5 AWS Cloud Adoption Framework (CAF): 6 perspectives

**Business-side:** **Business**, **People**, **Governance**
**Technical-side:** **Platform**, **Security**, **Operations**

> Hook: "**B**ig **P**eople **G**overn; **P**latforms **S**ecure **O**perations."

- **People** = training, culture, org change ("staff need new skills")
- **Governance** = managing risk, program/project management
- **Platform** = architecture, building the cloud environment
- **Operations** = running and monitoring workloads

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
- **AWS Migration Hub**: track migrations in one place
- **AWS Application Migration Service (MGN)**: lift-and-shift servers
- **AWS Database Migration Service (DMS)**: migrate databases with minimal downtime
- **AWS Schema Conversion Tool (SCT)**: convert DB schema (e.g., Oracle → Aurora)
- **AWS Snow Family**: physical devices for moving huge data offline
  - **Snowcone** (small, TBs), **Snowball Edge** (tens of TBs, can compute). For exabyte-scale moves, multiple Snowball devices or AWS DataSync over Direct Connect. (Snowmobile, the 100 PB truck, is retired but may appear in older questions.)
- **AWS DataSync**: online data transfer to AWS storage

---

## 🧠 Memory hooks (re-read before bed)
- 6 advantages: **variable expense, economies of scale, stop guessing capacity, speed/agility, no data centers, global in minutes**
- Region → AZs (3+) → data centers. Edge Locations = CloudFront.
- High availability = **multiple AZs**. Disaster recovery = **multiple Regions**.
- WAF pillars: **Ops, Security, Reliability, Performance, Cost, Sustainability**
- 7 Rs: Rehost, Replatform, Refactor, Repurchase, Retire, Retain, Relocate

---

## ✅ Self-check quiz (answers at bottom, no peeking)

1. Which advantage of cloud lets a company avoid buying servers for peak holiday traffic that sit idle the rest of the year?
   A) Economies of scale B) Stop guessing capacity C) Go global in minutes D) Increase speed and agility
2. A company must keep customer data inside Germany. What is the MOST important factor in choosing a Region?
   A) Pricing B) Latency C) Compliance / data sovereignty D) Service availability
3. What is an Availability Zone?
   A) A content cache location B) One or more discrete data centers in a Region C) A geographic area containing Regions D) An on-prem AWS rack
4. Which service uses Edge Locations to deliver content with low latency?
   A) Amazon S3 B) Amazon CloudFront C) Amazon EC2 D) AWS Outposts
5. Which Well-Architected pillar focuses on the ability to recover from failures?
   A) Performance Efficiency B) Operational Excellence C) Reliability D) Security
6. Moving an app to EC2 without changes is called:
   A) Replatform B) Refactor C) Rehost D) Repurchase
7. Replacing an on-prem CRM with a SaaS CRM is:
   A) Retire B) Repurchase C) Relocate D) Retain
8. Which CAF perspective deals with staff training and organizational change?
   A) Business B) People C) Governance D) Operations
9. A company needs to transfer 60 TB from a site with slow internet. Best choice?
   A) AWS DataSync B) AWS Snowball Edge C) Amazon S3 Transfer Acceleration D) AWS DMS
10. Which service runs AWS infrastructure in a customer's own data center?
    A) Local Zones B) Wavelength C) AWS Outposts D) Edge Locations
11. Paying only for compute when you use it, instead of buying servers upfront, describes:
    A) Trade fixed expense for variable expense B) Economies of scale C) Elasticity D) Agility
12. Which Well-Architected pillar is about minimizing environmental impact?
    A) Cost Optimization B) Sustainability C) Performance Efficiency D) Reliability

<details>
<summary><b>Answers (click to reveal)</b></summary>

1. **B**: you no longer pre-buy for peak
2. **C**: legal requirement beats everything
3. **B**
4. **B**
5. **C**
6. **C**: lift and shift
7. **B**: drop and shop
8. **B**
9. **B**: offline physical transfer for large data over slow links
10. **C**
11. **A**
12. **B**

**Score 10+/12?** Great, move on. **Below 9?** Re-read sections 1.2, 1.4 and 1.6.
</details>
