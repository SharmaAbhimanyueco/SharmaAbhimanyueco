# ⚡ Exam-morning warm-up

**10 questions · 10 minutes · no notes.** Take it 1–2 hours before your exam (or at least 30 minutes before).

These questions are deliberately **medium difficulty**. The goal is to switch your brain into "AWS mode" and start the exam feeling confident, not to learn anything new. If you miss one, read the explanation, glance at that line in the [cheat sheet](../cheat-sheet.md), and move on. **No new topics today.**

---

**Q1.** An order service sometimes can't keep up with traffic spikes. The company wants incoming orders to wait safely until the processing servers are ready. Which service should it use?
- A) Amazon SNS
- B) Amazon SQS
- C) Amazon EventBridge
- D) Amazon CloudWatch

**Q2.** Which service runs SQL queries directly on files stored in S3, with no servers to manage?
- A) Amazon Athena
- B) Amazon Redshift
- C) Amazon RDS
- D) AWS Glue

**Q3.** Which service lets a company build a generative AI application with foundation models from several providers, through one API?
- A) Amazon SageMaker AI
- B) Amazon Rekognition
- C) Amazon Bedrock
- D) Amazon Comprehend

**Q4.** Which service creates the same infrastructure again and again from a template?
- A) AWS Systems Manager
- B) AWS Config
- C) AWS CloudTrail
- D) AWS CloudFormation

**Q5.** Under the shared responsibility model, which of these is AWS's responsibility?
- A) Physical security of the data centers
- B) Encrypting customer data
- C) IAM user permissions
- D) Security group rules

**Q6.** Which EC2 option is the lowest cost for fault-tolerant batch jobs that can stop and restart at any time?
- A) On-Demand Instances
- B) Reserved Instances
- C) Dedicated Instances
- D) Spot Instances

**Q7.** A company wants an email alert when this month's AWS costs are forecast to go over $500. Which service should it use?
- A) AWS Cost Explorer
- B) AWS Budgets
- C) AWS Pricing Calculator
- D) AWS Trusted Advisor

**Q8.** Which is the cheapest storage for records kept for 10 years and almost never read, where waiting up to 48 hours for a file is fine?
- A) S3 Standard-IA
- B) S3 Glacier Instant Retrieval
- C) S3 Glacier Deep Archive
- D) S3 One Zone-IA

**Q9.** Which service tracks how resource settings change over time and checks them against rules?
- A) AWS Config
- B) AWS CloudTrail
- C) Amazon CloudWatch
- D) Amazon Inspector

**Q10.** Which TWO are the customer's responsibility when using Amazon EC2? (Choose TWO)
- A) Patching the guest operating system
- B) Maintaining the physical host servers
- C) Configuring security groups
- D) Securing the data center's network cabling
- E) Replacing failed disks

---

<details>
<summary><b>Answers</b></summary>

| # | Answer | Why |
|---|---|---|
| 1 | B | SQS = queue (buffer and decouple). SNS pushes notifications out right away; it doesn't hold work. |
| 2 | A | Athena = serverless SQL on S3. Redshift means loading the data into a warehouse first. |
| 3 | C | Bedrock = foundation models through an API. SageMaker AI = build and train your own models. |
| 4 | D | CloudFormation = Infrastructure as Code. |
| 5 | A | AWS = security OF the cloud (buildings, hardware, global network). The customer = security IN the cloud. |
| 6 | D | Interruptible + lowest cost = Spot. |
| 7 | B | Budgets = alerts, including on forecast spending. Cost Explorer = looking at past costs. |
| 8 | C | Deep Archive = cheapest storage, retrieval in 12–48 hours. |
| 9 | A | Config = settings history and compliance rules. CloudTrail = who did what. |
| 10 | A, C | On EC2, you own the guest OS, your apps, your data and your firewall rules. AWS owns the hardware and buildings. |

</details>

---

## 🧭 Last reminders before you start

1. **Read the last line of the question first.** Know what you're choosing before you read the story: "MOST cost-effective", "LEAST operational overhead", "Choose TWO".
2. **Spot the trigger words.** "Steady for 3 years" → RIs/Savings Plans · "can be interrupted" → Spot · "who did it" → CloudTrail · "estimate before building" → Pricing Calculator · "alert when" → Budgets.
3. **Eliminate first.** Usually two options are clearly wrong. Then choose between the last two.
4. **Flag and move on.** If you're stuck for more than 90 seconds, pick your best guess, flag it, and come back at the end.
5. **Never leave a blank.** There's no penalty for guessing.
6. **Pace:** 65 questions in 90 minutes is about 80 seconds each. At question 33, you should have about 45 minutes left.
7. **Stay calm on weird questions.** 15 of the 65 questions are unscored test questions, so one strange question may not even count.
