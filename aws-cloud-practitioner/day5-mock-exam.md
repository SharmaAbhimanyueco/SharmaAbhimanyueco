# Day 5: Mock Exam + Final Revision

**Time:** 3 hours

| Block | Time | Task |
|---|---|---|
| 1 | 60 min | Take the **40-question mock exam** below. Use a timer and don't look at notes |
| 2 | 45 min | Mark it. For every wrong answer, re-read that section of the day file and log it in `my-mistakes.md` |
| 3 | 45 min | Read [cheat-sheet.md](cheat-sheet.md) top to bottom **twice** |
| 4 | 30 min | Re-read all 4 "🧠 Memory hooks" boxes + your `my-mistakes.md` |

**Pass mark for this mock: 30/40 (75%)**, which gives you a safety margin above the real 70%.
- **34+**: you're ready. Book or sit the exam.
- **28–33**: focus on your weakest domain, then do a second practice set.
- **Below 28**: tell me which questions you missed and I'll re-teach those topics.

---

## Mock exam (40 questions)

1. Which benefit of AWS allows a company to pay a lower variable cost because AWS aggregates usage from hundreds of thousands of customers?
   A) Stop guessing capacity B) Benefit from massive economies of scale C) Go global in minutes D) Increase speed and agility

2. A company wants its application to remain available if a single data center fails. What should it do?
   A) Deploy in multiple Regions only B) Deploy across multiple Availability Zones C) Use a larger instance D) Use Edge Locations

3. Under the Shared Responsibility Model, which is AWS's responsibility?
   A) Configuring security groups B) Encrypting customer data C) Maintaining the hypervisor D) Managing IAM users

4. Which service records all API calls made in an AWS account?
   A) CloudWatch B) CloudTrail C) AWS Config D) X-Ray

5. A company wants to reduce costs for a workload running 24/7 for the next year, with flexibility to change instance families. Best option?
   A) Spot Instances B) Compute Savings Plans C) On-Demand D) Dedicated Hosts

6. Which S3 storage class is best for data that is accessed unpredictably?
   A) S3 Standard-IA B) S3 Intelligent-Tiering C) S3 Glacier Flexible Retrieval D) S3 One Zone-IA

7. Which AWS service provides DDoS protection at no additional cost?
   A) AWS WAF B) AWS Shield Standard C) AWS Shield Advanced D) GuardDuty

8. Which pillar of the Well-Architected Framework includes "performing operations as code"?
   A) Reliability B) Operational Excellence C) Performance Efficiency D) Security

9. A company needs to analyze their AWS spending over the past 6 months, grouped by service. Which tool?
   A) Pricing Calculator B) Cost Explorer C) AWS Budgets D) Trusted Advisor

10. Which service lets you provision a virtual private section of the AWS Cloud?
    A) Amazon VPC B) AWS Direct Connect C) Route 53 D) CloudFront

11. Which service provides recommendations to reduce cost, improve security and increase performance?
    A) AWS Config B) Trusted Advisor C) Inspector D) Systems Manager

12. A startup wants to run a simple WordPress site with predictable monthly pricing and minimal AWS knowledge. Best service?
    A) EC2 B) Amazon Lightsail C) EKS D) Elastic Beanstalk

13. Which database is best for a social network that needs to model relationships between users?
    A) RDS B) DynamoDB C) Neptune D) Redshift

14. Which is a customer responsibility when using AWS Lambda?
    A) Patching the OS B) Managing the runtime infrastructure C) Function code and IAM permissions D) Scaling servers

15. Which TWO actions are IAM best practices? (Choose TWO)
    A) Share access keys between developers B) Enable MFA on the root user C) Use the root user for daily tasks D) Grant least privilege E) Embed access keys in code

16. A company wants to migrate its Oracle database to Amazon Aurora with minimal downtime. Which TWO services help? (Choose TWO)
    A) AWS DMS B) AWS Schema Conversion Tool C) AWS Snowcone D) AWS DataSync E) Amazon Athena

17. Which service provides a dedicated private network connection from on-premises to AWS?
    A) AWS VPN B) AWS Direct Connect C) Internet Gateway D) Transit Gateway

18. Which service stores and automatically rotates database credentials?
    A) KMS B) Secrets Manager C) CloudHSM D) IAM

19. A company wants to know if any S3 buckets contain credit card numbers. Which service?
    A) GuardDuty B) Macie C) Inspector D) Detective

20. Which support plan provides access to a pool of Technical Account Managers?
    A) Business B) Enterprise On-Ramp C) Developer D) Basic

21. Which service is a fully managed NoSQL key-value database?
    A) Aurora B) DynamoDB C) ElastiCache D) Redshift

22. Which component caches content close to users to reduce latency?
    A) Availability Zone B) Region C) Edge Location D) VPC

23. Which EC2 option offers the largest discount but can be interrupted by AWS with a 2-minute warning?
    A) Reserved B) Spot C) Savings Plan D) On-Demand

24. Which migration strategy involves moving an app to the cloud with small optimizations, like moving a database to RDS?
    A) Rehost B) Replatform C) Refactor D) Retain

25. Which service helps a company centrally manage billing for multiple AWS accounts?
    A) AWS Organizations B) IAM C) Cost Explorer D) Control Tower only

26. Which service lets you visualize data with interactive BI dashboards?
    A) Athena B) QuickSight C) Glue D) Kinesis

27. Which service would you use to process real-time streaming clickstream data?
    A) SQS B) Kinesis C) Redshift D) Glue

28. Which service checks EC2 instances for software vulnerabilities?
    A) Inspector B) GuardDuty C) Shield D) Macie

29. Which is TRUE about Security Groups?
    A) They are stateless B) They support explicit deny rules C) They act at the instance level D) They act at the subnet level

30. Where can a company get AWS's ISO and PCI compliance reports for an auditor?
    A) AWS Artifact B) AWS Config C) Audit Manager D) Security Hub

31. Which service uses templates to create and manage AWS resources in a repeatable way?
    A) CloudFormation B) Elastic Beanstalk C) OpsWorks D) Systems Manager

32. Which storage is attached to a single EC2 instance as a block-level volume and persists after the instance stops?
    A) Instance Store B) Amazon EBS C) Amazon EFS D) Amazon S3

33. A company needs to transfer 50 TB of data and has limited bandwidth. Most practical option?
    A) Direct Connect B) Snowball Edge C) Site-to-Site VPN D) CloudFront

34. Which service converts speech in recorded customer calls into text?
    A) Polly B) Transcribe C) Comprehend D) Lex

35. Which support plan is the minimum that provides full Trusted Advisor checks?
    A) Basic B) Developer C) Business D) Enterprise

36. Which service is used for sending notifications via SMS and email to subscribers (pub/sub)?
    A) SQS B) SNS C) EventBridge D) Step Functions

37. Which factor does NOT typically affect the choice of an AWS Region?
    A) Compliance requirements B) Proximity to customers C) Number of IAM users D) Service availability

38. Which service can manage and apply patches across a fleet of EC2 instances?
    A) AWS Systems Manager B) AWS Config C) Trusted Advisor D) CloudTrail

39. Which TWO are benefits of using Amazon RDS instead of a database on EC2? (Choose TWO)
    A) Automatic backups B) Full OS root access C) Automated patching of the DB engine D) Unlimited free storage E) No need for any security configuration

40. A company wants to build and train its own custom machine learning model. Which service?
    A) Rekognition B) SageMaker AI C) Comprehend D) Polly

---

<details>
<summary><b>Answer key + explanations (only after you finish!)</b></summary>

| # | Ans | Why |
|---|---|---|
| 1 | B | Aggregated usage leads to economies of scale |
| 2 | B | Multi-AZ gives high availability |
| 3 | C | Hypervisor = security OF the cloud |
| 4 | B | CloudTrail = API audit |
| 5 | B | Compute Savings Plans are flexible across families |
| 6 | B | Unknown pattern → Intelligent-Tiering |
| 7 | B | Shield Standard is free and automatic |
| 8 | B | Operational Excellence |
| 9 | B | Cost Explorer analyzes past spending |
| 10 | A | VPC |
| 11 | B | Trusted Advisor |
| 12 | B | Lightsail = simple, predictable price |
| 13 | C | Neptune = graph |
| 14 | C | Customer owns code, data and permissions |
| 15 | B, D | |
| 16 | A, B | SCT converts the schema, DMS moves the data |
| 17 | B | Direct Connect |
| 18 | B | Secrets Manager |
| 19 | B | Macie finds sensitive data in S3 |
| 20 | B | Enterprise On-Ramp = pool of TAMs |
| 21 | B | DynamoDB |
| 22 | C | Edge Location (CloudFront) |
| 23 | B | Spot |
| 24 | B | Replatform |
| 25 | A | Organizations consolidated billing |
| 26 | B | QuickSight |
| 27 | B | Kinesis |
| 28 | A | Inspector |
| 29 | C | Stateful, instance-level, allow-only |
| 30 | A | Artifact |
| 31 | A | CloudFormation |
| 32 | B | EBS persists; Instance Store doesn't |
| 33 | B | Snowball Edge |
| 34 | B | Transcribe |
| 35 | C | Business |
| 36 | B | SNS |
| 37 | C | IAM is global and doesn't depend on Region |
| 38 | A | Systems Manager Patch Manager |
| 39 | A, C | Managed service benefits |
| 40 | B | SageMaker AI = custom ML |

**Score by domain** (to find your weak spot):
- Cloud Concepts: 1, 2, 8, 22, 24, 33, 37
- Security: 3, 4, 7, 14, 15, 18, 19, 28, 29, 30
- Technology: 5, 6, 10, 12, 13, 16, 17, 21, 23, 26, 27, 31, 32, 34, 36, 38, 39, 40
- Billing/Support: 9, 11, 20, 25, 35
</details>

---

## Night before the exam
- ✅ Read `cheat-sheet.md` once. **No new topics.**
- ✅ Sleep 7+ hours. Sleep is when memory consolidates.
- ✅ Online exam: test your system with the OnVUE check the day before, and clear your desk. Test centre: arrive 30 minutes early with your ID.
