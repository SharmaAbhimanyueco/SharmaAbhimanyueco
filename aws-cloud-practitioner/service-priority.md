# Service Priority Map: what to learn deeply and what to skim

AWS has 200+ services. The exam expects you to **understand** about 35 and **recognize** about 40 more. This map tells you which is which.

| Tag | Meaning | How much effort |
|---|---|---|
| 🔴 **Must understand** | Shows up often, frequently in tricky scenario questions | Know what it does, when to pick it, and what it gets confused with |
| 🟡 **Recognize** | Appears occasionally, usually as "which service does X?" | Know its one-line purpose |
| ⚪ **Skip-able** | Rare. Learn only if you have spare time | Glance once |

> **Study order:** all 🔴 first (every day), 🟡 second, ⚪ only on a good day.

---

## 🔴 Must understand (about 35), each with a "like I'm new" analogy

### Global infrastructure
| Service / concept | What it does | Analogy |
|---|---|---|
| **Region** | A geographic area with multiple data centers | A city where AWS has offices |
| **Availability Zone (AZ)** | Separate data center(s) in a Region | Separate buildings in that city, on different power grids |
| **Edge Location** | Mini-site that caches content near users | Neighborhood corner shop stocking popular items |

### Security
| Service | What it does | Analogy |
|---|---|---|
| **IAM** | Users, groups, roles and permissions | The office's ID badge system |
| **IAM Role** | Temporary permissions for a service or user | A visitor badge that expires |
| **AWS Organizations** | Manage many AWS accounts; one combined bill; SCP rules | Head office controlling all branch offices |
| **AWS Shield** | DDoS protection | Crowd-control barriers outside the shop |
| **AWS WAF** | Blocks web attacks (SQL injection, XSS) | Bag check at the door looking for specific dangerous items |
| **Amazon GuardDuty** | Detects suspicious activity using ML | Security camera AI that flags odd behavior |
| **Amazon Inspector** | Scans for software vulnerabilities | Building inspector checking for unlocked windows |
| **Amazon Macie** | Finds sensitive personal data in S3 | Sniffer dog trained to find passports and credit cards |
| **AWS KMS** | Creates and manages encryption keys | A key-cutting and key-storage service |
| **AWS Secrets Manager** | Stores passwords and changes them automatically | A password manager that also changes your passwords for you |
| **AWS CloudTrail** | Logs every action (API call) in your account | CCTV plus sign-in book: *who* did *what*, *when* |
| **Amazon CloudWatch** | Monitors performance; sends alarms | Car dashboard: speed, fuel, warning lights |
| **AWS Config** | Tracks how resources' settings change over time | "Before and after" photos of every room |
| **AWS Artifact** | Download AWS's compliance certificates | AWS's file of official inspection certificates |
| **AWS Trusted Advisor** | Checks your account and recommends improvements | A consultant walking around saying "you could save money here, lock that there" |

### Compute
| Service | What it does | Analogy |
|---|---|---|
| **Amazon EC2** | Rent virtual servers | Renting an empty apartment: you furnish and maintain it |
| **EC2 pricing (On-Demand, Reserved, Savings Plans, Spot, Dedicated)** | Ways to pay for EC2 | Hotel by the night / annual lease / standby airline ticket / private villa |
| **AWS Lambda** | Run code without servers | A taxi: pay per ride, no car to maintain |
| **EC2 Auto Scaling** | Adds or removes servers automatically | Restaurant calling in extra staff when it gets busy |
| **Elastic Load Balancing** | Spreads traffic across servers | Restaurant host seating guests at free tables |
| **AWS Elastic Beanstalk** | Upload code; AWS sets up everything underneath | A furnished apartment, ready to move in |

### Storage
| Service | What it does | Analogy |
|---|---|---|
| **Amazon S3** | Object storage, practically unlimited | Coat check / Google Drive for apps |
| **S3 storage classes** | Cheaper tiers for less-used data | Your wardrobe (daily) → attic (sometimes) → offsite storage unit (rarely) |
| **Amazon EBS** | A hard drive for one EC2 instance | The hard drive inside your laptop |
| **Amazon EFS** | Shared file system for many servers | Shared office drive |

### Databases
| Service | What it does | Analogy |
|---|---|---|
| **Amazon RDS** | Managed SQL databases | A filing cabinet AWS dusts, repairs and backs up for you |
| **Amazon Aurora** | AWS's own high-performance SQL database | RDS's premium, turbo-charged model |
| **Amazon DynamoDB** | Serverless NoSQL; super fast | Labeled sticky notes you can grab instantly, millions per second |
| **Amazon Redshift** | Data warehouse for analytics | Research library for big reports |

### Networking
| Service | What it does | Analogy |
|---|---|---|
| **Amazon VPC** | Your private network in AWS | Your own gated community |
| **Security Group vs NACL** | Firewall per instance vs per subnet | Guard at your apartment door vs guard at the street gate |
| **Amazon CloudFront** | CDN (caches content near users) | Local delivery hubs |
| **Amazon Route 53** | DNS | The internet's phone book |
| **AWS Direct Connect** | Private dedicated line to AWS | A private road from your office to AWS |
| **AWS Site-to-Site VPN** | Encrypted tunnel over the internet | A secret tunnel under the public highway |

### Billing & support
| Tool | What it does | Analogy |
|---|---|---|
| **AWS Pricing Calculator** | Estimate costs before building | A quote from a builder |
| **AWS Cost Explorer** | Analyze past spending | Your bank statement with charts |
| **AWS Budgets** | Alerts when spending crosses a limit | A spending alert from your bank app |
| **Support plans** | Levels of help from AWS | Phone support tiers: free FAQ → priority hotline → personal account manager |

### Concepts (not services, but 🔴)
Shared Responsibility Model · 6 advantages of cloud · Well-Architected 6 pillars · 7 Rs of migration · High availability (multi-AZ) vs disaster recovery (multi-Region)

---

## 🟡 Recognize (one line each is enough)

**Security & identity:** IAM Access Analyzer (resources shared outside your account) · IAM credential report · IAM Identity Center (SSO across accounts) · Cognito (login for your app's users) · Detective (investigate findings) · Security Hub (central security dashboard) · CloudHSM (dedicated key hardware) · Certificate Manager (SSL certificates) · Firewall Manager (firewall rules across accounts) · Control Tower (multi-account setup) · Audit Manager

**Compute:** ECS (containers) · EKS (Kubernetes) · Fargate (serverless containers) · Lightsail (simple VPS) · AWS Outposts (AWS in your data center) · Local Zones (AWS in big cities) · Wavelength (AWS inside 5G networks) · AWS Batch · ECR (container images)

**Storage:** S3 Glacier tiers · Instance Store (temporary disk) · FSx (Windows file system) · Storage Gateway (hybrid on-prem ↔ AWS) · AWS Backup · Snowball Edge (offline data transfer; closed to new customers since Nov 2025, but still on the exam) · DataSync (online transfer) · Transfer Family (SFTP into S3)

**Databases:** Aurora Serverless / Global Database · DynamoDB global tables · DAX (DynamoDB cache) · ElastiCache (cache) · Neptune (graph) · DocumentDB (MongoDB) · DMS (database migration) · Schema Conversion Tool

**Networking:** Internet Gateway · NAT Gateway · Transit Gateway · VPC Peering · Global Accelerator · API Gateway

**Management:** CloudFormation (IaC; StackSets for many accounts and Regions) · Systems Manager (patch and manage servers; Session Manager = shell with no SSH) · Health Dashboard · Compute Optimizer (right-sizing) · Well-Architected Tool · Service Catalog · CloudShell / CLI / SDK

**Integration:** SQS (queue) · SNS (notifications) · EventBridge (events) · Step Functions (workflows) · Amazon MQ (managed ActiveMQ/RabbitMQ) · SES (bulk email)

**Analytics:** Athena (SQL on S3) · Kinesis (real-time streams) · Glue (ETL) · QuickSight (dashboards; now part of Amazon Quick) · EMR (big data) · OpenSearch (log search)

**AI/ML:** SageMaker AI (custom ML) · Bedrock (generative AI) · Amazon Q (AI assistant) · Rekognition (images) · Comprehend (text sentiment) · Polly (text → speech) · Transcribe (speech → text) · Translate · Lex (chatbots) · Textract (scanned documents)

**Billing:** Cost and Usage Report · Cost allocation tags (must be activated) · Budgets actions · Consolidated billing · Free Tier · Cost Anomaly Detection

**Migration & help:** Application Discovery Service · Migration Evaluator · Migration Hub · Application Migration Service · re:Post · AWS Marketplace · Professional Services / Partner Network

---

## ⚪ Skip-able (glance once if time allows)

Kendra · Personalize · Forecast · Fraud Detector · Keyspaces · Timestream · QLDB · MemoryDB · AppSync · Amplify · X-Ray · CodeCommit/CodeBuild/CodeDeploy/CodePipeline · WorkSpaces · AppStream 2.0 · Connect · IoT Core · Device Farm · Ground Station · Lake Formation · License Manager · AWS IQ · Elastic Disaster Recovery · App Runner
