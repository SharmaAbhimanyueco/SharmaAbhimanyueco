# 🎯 Mock Exam B: 25-question second check, harder than the real exam

**25 questions · 35 minutes · no notes.** Use it in one of two ways:

1. **If Mock A was borderline (42–48/65):** re-read your weakest day first, then take this. **18+/25 (72%) → go.**
2. **As extra practice the day before your exam:** after you've reviewed Mock A's misses.

The questions are new, they cover all five days, and several target topics Mock A only touched lightly. Like Mock A, it's **harder than the real exam on purpose**.

---

**Q1.** An IAM policy attached to a user in a member account allows `ec2:TerminateInstances`. The Service Control Policy (SCP) applied to that account denies `ec2:TerminateInstances`. What happens when the user tries to terminate an instance?
- A) It's allowed, because IAM policies take priority over SCPs
- B) It's denied, because the SCP limits what's possible in the account and an explicit deny always wins
- C) It's allowed, because SCPs only apply to the root user
- D) It's allowed, but only for instances the user created

**Q2.** Which AWS CAF perspective makes sure cloud investments speed up the company's digital transformation and business outcomes, with capabilities such as strategy management, portfolio management and product management?
- A) Governance
- B) People
- C) Business
- D) Platform

**Q3.** A company already runs Kubernetes on premises and wants to keep using Kubernetes on AWS, but without managing any servers for its containers. Which option fits BEST?
- A) Amazon ECS on EC2
- B) AWS Elastic Beanstalk
- C) Amazon EKS on self-managed EC2 nodes
- D) Amazon EKS with AWS Fargate

**Q4.** A company wants an automatic alert when its spending suddenly behaves unusually (for example, one service's daily cost jumps compared with its normal pattern), without setting a fixed dollar threshold. Which service should it use?
- A) AWS Cost Anomaly Detection
- B) AWS Budgets
- C) AWS Pricing Calculator
- D) AWS Cost and Usage Report

**Q5.** A company wants to make sure no S3 bucket in its account can ever be made public, including buckets created in the future. What is the SIMPLEST way to do this?
- A) Check every bucket's policy once a week
- B) Turn on S3 Block Public Access at the account level
- C) Turn on S3 Versioning for every bucket
- D) Encrypt every bucket with SSE-KMS

**Q6.** A social network wants to store and quickly query relationships between users, such as "friends of friends who like the same band". Which database fits BEST?
- A) Amazon Redshift
- B) Amazon DynamoDB
- C) Amazon Neptune
- D) Amazon RDS for MySQL

**Q7.** An online shop's traffic triples during a 2-hour flash sale. Its AWS resources grow automatically to handle the load and shrink back afterwards, so the shop pays only for what it uses. Which cloud concept is this?
- A) Elasticity
- B) High availability
- C) Fault tolerance
- D) Economies of scale

**Q8.** A company must show German users a German version of its website and French users a French version, based on where each user is. Which Route 53 routing policy should it use?
- A) Weighted
- B) Latency-based
- C) Failover
- D) Geolocation

**Q9.** A company notices that an EC2 instance in someone else's AWS account is sending spam and attacking its servers. Who should it report this to?
- A) AWS Support, through its own Business support plan
- B) The AWS Trust & Safety team (formerly the AWS Abuse team)
- C) AWS Artifact
- D) Amazon GuardDuty

**Q10.** Developers want to define AWS infrastructure as code in a programming language they already know, such as Python or TypeScript, instead of writing JSON or YAML templates. Which tool should they use?
- A) AWS CloudFormation templates written in YAML
- B) AWS Elastic Beanstalk
- C) AWS Cloud Development Kit (AWS CDK)
- D) AWS Systems Manager

**Q11.** In AWS Organizations with consolidated billing, which account pays the charges for all the member accounts?
- A) Each member account pays its own bill separately
- B) The management account
- C) The account with the highest usage that month
- D) A billing account that AWS chooses automatically each month

**Q12.** A company's policy says every S3 bucket must have versioning turned on. It wants to detect any bucket that doesn't, and fix it automatically. What should it use?
- A) AWS Config rules with automatic remediation
- B) AWS CloudTrail
- C) Amazon Inspector
- D) AWS Artifact

**Q13.** A company wants to publish a secure, scalable REST API for its mobile apps. Each request should run an AWS Lambda function, and the company needs request throttling and API keys. Which service should sit in front of the Lambda functions?
- A) Amazon CloudFront
- B) Application Load Balancer
- C) Amazon Route 53
- D) Amazon API Gateway

**Q14.** A company moves its self-managed Oracle database to Amazon RDS for Oracle. The application isn't changed, but AWS now handles backups and patching. Which migration strategy is this?
- A) Rehost
- B) Replatform
- C) Refactor
- D) Repurchase

**Q15.** Which TWO can be used as MFA devices for IAM users and the root user? (Choose TWO)
- A) A virtual authenticator app on a smartphone
- B) A second password
- C) A FIDO security key or passkey
- D) An IAM access key
- E) A security group

**Q16.** A company wants to search and analyze large volumes of application logs in near real time, with full-text search and dashboards. Which managed service fits BEST?
- A) Amazon OpenSearch Service
- B) Amazon Redshift
- C) Amazon RDS
- D) Amazon Neptune

**Q17.** A company's EC2 instances run steadily all year, but most of them use less than 20% of their CPU. Which TWO actions would lower costs the most? (Choose TWO)
- A) Move the instances to Dedicated Hosts
- B) Use AWS Compute Optimizer recommendations to right-size the instances
- C) Move all the instances to Spot, even though the work can't be interrupted
- D) Buy a Savings Plan for the steady usage, after right-sizing
- E) Add more instances so each one does less work

**Q18.** Under the shared responsibility model, who is responsible for turning on encryption at rest for an Amazon RDS database?
- A) AWS, which encrypts every RDS database automatically with no customer choice
- B) AWS Support, when the customer asks
- C) The customer, who chooses to enable encryption (with AWS KMS keys) for the database
- D) Nobody, because RDS databases can't be encrypted

**Q19.** A company's on-premises applications use Apache ActiveMQ for messaging. It wants to move them to AWS quickly, without rewriting the messaging code. Which service should it use?
- A) Amazon SQS
- B) Amazon MQ
- C) Amazon SNS
- D) Amazon Kinesis Data Streams

**Q20.** Which Well-Architected pillar includes the design principle "Stop guessing capacity"?
- A) Cost Optimization
- B) Performance Efficiency
- C) Operational Excellence
- D) Reliability

**Q21.** AWS will do scheduled maintenance next week on the hardware under one of a company's EC2 instances. Where would the company see this event, specific to its own resources?
- A) AWS Health Dashboard
- B) AWS Trusted Advisor
- C) Amazon CloudWatch Logs
- D) AWS Artifact

**Q22.** A company's business partners send files over SFTP. The company wants to receive the files directly into Amazon S3, without running its own SFTP servers. Which service should it use?
- A) AWS DataSync
- B) AWS Storage Gateway
- C) AWS Transfer Family
- D) Amazon EFS

**Q23.** A company wants to set up a new multi-account AWS environment quickly, following AWS best practices, with guardrails applied automatically to every account. Which service should it use?
- A) AWS Control Tower
- B) AWS Config
- C) AWS Trusted Advisor
- D) AWS Service Catalog

**Q24.** During migration planning, a company finds an old reporting application that nobody has used for a year. What should it do with this application?
- A) Rehost
- B) Retain
- C) Replatform
- D) Retire

**Q25.** A company wants to buy a pre-configured third-party firewall appliance that runs on AWS, billed through its AWS bill. Where should it look?
- A) AWS Marketplace
- B) AWS Artifact
- C) AWS Professional Services
- D) AWS re:Post

---

<details>
<summary><b>Answer key + explanations (only after you finish all 25!)</b></summary>

| # | Answer | Day | Why (and the trap) |
|---|---|---|---|
| 1 | B | 2 | SCPs set the maximum permissions for the whole account, and an explicit deny anywhere wins. Trap: SCPs apply to every user and role in a member account, including its root user, not just the root user. |
| 2 | C | 1 | Business = strategy, portfolio, product and business outcomes. Trap: Governance is about managing spend, benefits and risk. |
| 3 | D | 3 | EKS = managed Kubernetes; Fargate = no servers to manage. Trap: ECS is AWS's own container service, not Kubernetes. |
| 4 | A | 4 | Cost Anomaly Detection uses machine learning to learn your normal spending and alerts you to unusual spikes. Trap: Budgets needs a threshold that you set in advance. |
| 5 | B | 3 | Account-level Block Public Access overrides any policy or ACL that would make a bucket or object public, now and for future buckets. Encryption and versioning don't control public access. |
| 6 | C | 4 | Neptune is a graph database, built for highly connected data and relationship queries. Trap: other databases can store this data, but these queries become slow and complex. |
| 7 | A | 1 | Elasticity = growing and shrinking automatically with demand. High availability and fault tolerance are about surviving failures. |
| 8 | D | 4 | Geolocation routing answers based on where the user is (country or continent), which suits language and legal content rules. Trap: latency-based routing picks the fastest Region, which may not match the user's country. |
| 9 | B | 2 | Abuse involving AWS resources (spam, port scanning, attacks) is reported to AWS Trust & Safety. Trap: GuardDuty protects your own account; it doesn't take reports about others. |
| 10 | C | 5 | The CDK lets you write infrastructure in programming languages and turns it into CloudFormation templates for you. Trap: plain CloudFormation templates are JSON or YAML. |
| 11 | B | 4 | The management account (once called the payer or master account) pays for every account in the organization. |
| 12 | A | 2 | Config rules check resources against your rules continuously, and remediation actions can fix non-compliant resources automatically. Trap: CloudTrail records who did what; it doesn't check or fix settings. |
| 13 | D | 4 | API Gateway is the front door for APIs, with throttling, API keys and authorization, and it works directly with Lambda. Trap: a load balancer can call Lambda too, but it has no API keys or usage plans. |
| 14 | B | 1 | Replatform = "lift, tinker and shift": a small improvement (a managed database) without changing the application. Trap: rehosting would put Oracle on EC2 exactly as it was. |
| 15 | A, C | 2 | AWS supports passkeys and FIDO security keys, virtual authenticator apps, and hardware TOTP tokens. A second password isn't a second factor. |
| 16 | A | 5 | OpenSearch Service = search and log analytics, with dashboards. Trap: Redshift is a data warehouse for structured analytics, not full-text log search. |
| 17 | B, D | 3 | Right-size first (Compute Optimizer shows over-sized instances), then commit to a discount for the steady usage that's left. Spot doesn't fit work that can't be interrupted. |
| 18 | C | 2 | Encryption choices are the customer's. AWS provides the tools (KMS and RDS encryption settings), but you decide to use them. |
| 19 | B | 5 | Amazon MQ is managed ActiveMQ and RabbitMQ, so apps keep working over their standard protocols, unchanged. Trap: moving to SQS would mean code changes. |
| 20 | D | 1 | "Stop guessing capacity" is a Reliability design principle (it's also one of the six advantages of cloud). Trap: it sounds like cost or performance. |
| 21 | A | 5 | The Health Dashboard shows AWS events affecting your own resources, including scheduled maintenance. Trap: Trusted Advisor gives best-practice recommendations, not event notices. |
| 22 | C | 3 | Transfer Family provides managed SFTP, FTPS and FTP endpoints that save files into S3 or EFS. Trap: DataSync moves data between storage systems you control; it isn't an SFTP server for partners. |
| 23 | A | 2 | Control Tower sets up and governs a multi-account "landing zone" with built-in guardrails, using Organizations underneath. Trap: Config checks rules, but it doesn't build the environment. |
| 24 | D | 1 | Retire = switch it off. That saves money and leaves less to migrate. Trap: retain means keeping it running where it is. |
| 25 | A | 4 | AWS Marketplace is a catalog of third-party software you can buy and run on AWS, billed through your AWS bill. |

### 📊 Score by day

| Day | Questions | Total | My misses |
|---|---|---|---|
| Day 1 · Cloud concepts | 2, 7, 14, 20, 24 | 5 | |
| Day 2 · Security | 1, 9, 12, 15, 18, 23 | 6 | |
| Day 3 · Compute & storage | 3, 5, 17, 22 | 4 | |
| Day 4 · Databases, networking, billing | 4, 6, 8, 11, 13, 25 | 6 | |
| Day 5 · Other services | 10, 16, 19, 21 | 4 | |

**18+/25 → go.** Below 18 → move your exam 2–3 days later (free if you do it at least 24 hours before), re-read your weakest days, and send me your misses.

</details>
