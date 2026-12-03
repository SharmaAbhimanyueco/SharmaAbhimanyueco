# ⚡ Warm-up for Day 3: yesterday's material (Day 2) + Day 1

**8 questions · 10 minutes · no notes.** Do this before you open [Day 3](../day3-compute-storage.md). Questions 7 and 8 come from Day 1, so you see those topics a second time, two days later.

**Score:** 6+ → start today's lesson · 5 or fewer → first spend 5 minutes re-reading the 🧠 Memory hooks in [Day 2](../day2-security-compliance.md), then start. Log misses in [my-mistakes.md](../my-mistakes.md).

---

**Q1.** Under the shared responsibility model, who patches the guest operating system on an EC2 instance?
- A) AWS
- B) The customer
- C) AWS Support
- D) The hardware manufacturer

**Q2.** Which service records which user made which API call, and when?
- A) Amazon CloudWatch
- B) AWS Config
- C) AWS CloudTrail
- D) Amazon Inspector

**Q3.** Which service protects a web application from SQL injection and cross-site scripting attacks?
- A) AWS WAF
- B) AWS Shield Standard
- C) Amazon GuardDuty
- D) Amazon Macie

**Q4.** An application on EC2 needs to read files from an S3 bucket. What is the MOST secure way to give it permission?
- A) Store an IAM user's access keys in the application code
- B) Use the root user's access keys
- C) Make the bucket public
- D) Attach an IAM role to the EC2 instance

**Q5.** Which TWO statements about security groups are correct? (Choose TWO)
- A) They are stateful: if traffic is allowed in, the reply is allowed out automatically
- B) They support explicit deny rules
- C) They apply to a whole subnet
- D) They act as a virtual firewall for an instance
- E) AWS manages their rules, and customers can't change them

**Q6.** Where can a company download AWS's SOC reports and ISO certificates for its auditors?
- A) AWS Trusted Advisor
- B) AWS Artifact
- C) AWS Config
- D) Amazon Inspector

**Q7.** *(From Day 1)* A company replaces its self-hosted customer database application with a SaaS product. Which migration strategy is this?
- A) Rehost
- B) Replatform
- C) Repurchase
- D) Retain

**Q8.** *(From Day 1)* Which Well-Architected pillar focuses on a workload recovering from failures and meeting demand?
- A) Security
- B) Cost Optimization
- C) Operational Excellence
- D) Reliability

---

<details>
<summary><b>Answers</b></summary>

| # | Answer | Why |
|---|---|---|
| 1 | B | On EC2, everything from the guest OS upward is the customer's job. AWS patches only the hardware and the virtualization layer below it. |
| 2 | C | CloudTrail = who did what, and when (the audit log of API calls). Config = how settings changed. CloudWatch = metrics and alarms. |
| 3 | A | WAF filters web requests (SQL injection, XSS). Shield is for DDoS attacks. |
| 4 | D | Roles give temporary credentials that rotate automatically. Never put keys in code, and never use the root user. |
| 5 | A, D | Security groups are stateful, allow-only firewalls on an instance. Network ACLs are the subnet-level ones, with deny rules. |
| 6 | B | Artifact holds AWS's compliance reports and agreements. |
| 7 | C | Repurchase = switch to a different product, usually SaaS. |
| 8 | D | Reliability = recover from failure and meet demand. |

</details>
