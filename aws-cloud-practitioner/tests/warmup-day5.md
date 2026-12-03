# ⚡ Warm-up for Day 5: yesterday's material (Day 4) + Days 3 and 2

**8 questions · 10 minutes · no notes.** Do this before you open [Day 5](../day5-other-services-and-mock.md). Question 7 is from Day 3 and question 8 is from Day 2.

**Score:** 6+ → start today's lesson · 5 or fewer → first spend 5 minutes re-reading the 🧠 Memory hooks in [Day 4](../day4-databases-networking-billing.md), then start. Log misses in [my-mistakes.md](../my-mistakes.md).

---

**Q1.** Which RDS feature keeps a standby copy in another Availability Zone and fails over to it automatically?
- A) Read Replicas
- B) Multi-AZ deployment
- C) Automated backups
- D) Amazon ElastiCache

**Q2.** Which serverless NoSQL database gives single-digit-millisecond performance at any scale?
- A) Amazon DynamoDB
- B) Amazon RDS
- C) Amazon Redshift
- D) Amazon Neptune

**Q3.** Which firewall works at the subnet level and is stateless?
- A) Security group
- B) AWS WAF
- C) Network ACL
- D) AWS Shield

**Q4.** A company needs a dedicated, private connection from its data center to AWS that doesn't use the public internet. Which service should it use?
- A) AWS Site-to-Site VPN
- B) An internet gateway
- C) Amazon CloudFront
- D) AWS Direct Connect

**Q5.** Which tool estimates the cost of a new architecture before you build it?
- A) AWS Cost Explorer
- B) AWS Pricing Calculator
- C) AWS Budgets
- D) AWS Cost and Usage Report

**Q6.** In the classic lineup, which is the least expensive support plan with 24/7 phone support?
- A) Business
- B) Developer
- C) Basic
- D) Enterprise

**Q7.** *(From Day 3)* A workload will run steadily, 24/7, for the next 3 years. Which pricing option is the most cost-effective?
- A) On-Demand Instances
- B) Spot Instances
- C) Reserved Instances or a Savings Plan
- D) Dedicated Hosts

**Q8.** *(From Day 2)* Which service analyzes logs such as CloudTrail, VPC Flow Logs and DNS logs to detect threats?
- A) Amazon Inspector
- B) Amazon Macie
- C) AWS Config
- D) Amazon GuardDuty

---

<details>
<summary><b>Answers</b></summary>

| # | Answer | Why |
|---|---|---|
| 1 | B | Multi-AZ = availability (standby + automatic failover). Read Replicas = read performance. |
| 2 | A | DynamoDB = serverless NoSQL key-value, milliseconds at any scale. |
| 3 | C | Network ACL = subnet, stateless, allow and deny rules. Security group = instance, stateful, allow-only. |
| 4 | D | Direct Connect = private dedicated line. Site-to-Site VPN is encrypted, but it travels over the internet. |
| 5 | B | Pricing Calculator = a quote before you build. Cost Explorer = past spending. Budgets = alerts. |
| 6 | A | Business = the cheapest classic plan with 24/7 phone, chat and email. Developer is email only, in business hours. |
| 7 | C | Steady and predictable for 1–3 years = Reserved Instances or Savings Plans (up to ~72% off). |
| 8 | D | GuardDuty = threat detection from logs. Inspector = vulnerabilities. Macie = sensitive data. |

</details>
