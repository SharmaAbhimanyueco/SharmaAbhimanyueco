# ⚡ Warm-up for Day 4: yesterday's material (Day 3) + Days 2 and 1

**8 questions · 10 minutes · no notes.** Do this before you open [Day 4](../day4-databases-networking-billing.md). Question 7 is from Day 2 and question 8 is from Day 1.

**Score:** 6+ → start today's lesson · 5 or fewer → first spend 5 minutes re-reading the 🧠 Memory hooks in [Day 3](../day3-compute-storage.md), then start. Log misses in [my-mistakes.md](../my-mistakes.md).

---

**Q1.** Which EC2 pricing option gives up to 90% off for work that can be interrupted?
- A) On-Demand Instances
- B) Reserved Instances
- C) Dedicated Hosts
- D) Spot Instances

**Q2.** Which service runs code without servers and charges only for the compute time used?
- A) AWS Lambda
- B) Amazon EC2
- C) Amazon Lightsail
- D) Amazon EBS

**Q3.** Several Linux EC2 instances need to use the same file system at the same time. Which service should they use?
- A) Amazon EBS
- B) Amazon EFS
- C) Instance store
- D) S3 Glacier Deep Archive

**Q4.** A company's data has an unknown and changing access pattern. Which S3 storage class saves money automatically?
- A) S3 Standard
- B) S3 One Zone-IA
- C) S3 Intelligent-Tiering
- D) S3 Glacier Deep Archive

**Q5.** What happens to the data on an instance store volume when the instance is stopped?
- A) It's lost
- B) It's saved to S3 automatically
- C) It's moved to EBS
- D) It's kept for 30 days

**Q6.** A developer wants to upload code and have AWS take care of capacity, load balancing, scaling and health monitoring. Which service fits?
- A) Amazon EC2
- B) AWS CloudFormation
- C) Amazon EKS
- D) AWS Elastic Beanstalk

**Q7.** *(From Day 2)* Which service uses machine learning to find sensitive data, such as personal information, in S3?
- A) Amazon GuardDuty
- B) Amazon Macie
- C) Amazon Inspector
- D) AWS Shield

**Q8.** *(From Day 1)* What is the simplest way to keep an application running if one data center fails?
- A) Use a bigger EC2 instance
- B) Run it in several edge locations
- C) Run it across multiple Availability Zones
- D) Take a backup every day

---

<details>
<summary><b>Answers</b></summary>

| # | Answer | Why |
|---|---|---|
| 1 | D | Spot = spare capacity, up to 90% off, but AWS can take it back with 2 minutes' notice. |
| 2 | A | Lambda = serverless functions, billed per request and per millisecond of run time. |
| 3 | B | EFS = shared file system for many Linux instances. An EBS volume normally attaches to one instance. |
| 4 | C | Intelligent-Tiering moves objects between tiers for you when you can't predict access. |
| 5 | A | Instance store is temporary, so its data is lost when the instance stops. EBS keeps it. |
| 6 | D | Beanstalk (PaaS): upload the code and AWS runs the environment. |
| 7 | B | Macie = sensitive data (PII) in S3. GuardDuty = threats. Inspector = vulnerabilities. |
| 8 | C | Multiple AZs = separate data centers in one Region. A backup restores data later; it doesn't keep the app running. |

</details>
