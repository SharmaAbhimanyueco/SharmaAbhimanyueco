# CLF-C02 Last-Minute Cheat Sheet

Read it once the night before and once on exam morning. **No new topics after this.**

---

## Cloud concepts (Day 1)
- **6 advantages:** variable expense · economies of scale · stop guessing capacity · speed and agility · no data centers to run · global in minutes
- **Region** (geography) → **AZs** (3+, separate data centers) · **Edge locations** = CloudFront + Route 53 · Data stays in its Region unless **you** move it
- **High availability** = multi-AZ (a short failover is OK) · **Fault tolerance** = zero interruption · **Disaster recovery** = multi-Region
- **Outposts** = AWS in your building · **Local Zones** = near big cities · **Wavelength** = inside 5G networks
- **Choosing a Region:** compliance (laws) → proximity (latency) → service availability → pricing
- **Well-Architected pillars:** Operational Excellence · Security · Reliability · Performance Efficiency · Cost Optimization · Sustainability. The **Well-Architected Tool** is free.
- **Design-principle traps:** stop guessing capacity → **Reliability** · go global / use serverless / democratize technology → **Performance Efficiency** · consumption model / attribute expenditure → **Cost** · operations as code / small reversible changes → **Operational Excellence** · identity / traceability → **Security** · maximize utilization → **Sustainability**
- **CAF:** Business (strategy, portfolio) · People (training, culture) · Governance (spend, benefits, risk) | Platform (architecture, CI/CD) · Security (identity, threats) · Operations (observability, incidents, patching)
- **7 Rs:** Rehost (lift-and-shift) · Replatform (e.g., to RDS) · Refactor (rewrite) · Repurchase (SaaS) · Retire (switch off) · Retain (keep for now) · Relocate (VMware Cloud on AWS)
- **Migration tools:** Application Discovery Service (discover servers) → Migration Evaluator (business case) → Application Migration Service (move servers) · DMS + SCT (databases) · Migration Hub (track) · Snowball Edge (offline, huge data) · DataSync (online)
- **Economics:** TCO includes power, cooling, space and staff · BYOL vs license-included · right-size · managed services cut operating effort

## Security (Day 2)
- AWS = security **OF** the cloud · Customer = security **IN** the cloud (data, IAM, guest OS, security groups, encryption choices). Serverless (Lambda, DynamoDB, S3): you own code, IAM and data.
- **Inherited** = physical and environmental · **Shared** = patching, configuration, training · **Customer-specific** = your own zones
- **Root user:** MFA on, no access keys, no daily use. **Root-only:** close the account · change root email/password · restore locked-out IAM permissions · activate IAM access to billing · RI Marketplace seller · S3 MFA Delete
- **IAM:** least privilege · groups · roles (temporary; EC2 → role; auditors → cross-account role) · MFA (passkeys/FIDO keys, authenticator apps, hardware tokens) · **explicit deny always wins** · leaked keys → deactivate now
- **Access Analyzer** = resources shared outside your account · **Credential report** = every user's password, key and MFA status
- **Organizations:** consolidated billing · **SCPs** set the maximum and never grant (they apply to member-account root users too) · **Control Tower** = landing zone with guardrails · **Identity Center** = employee SSO (Active Directory) · **Cognito** = your app's customers (social logins)

| Need | Service |
|---|---|
| DDoS | Shield (Standard free and automatic; Advanced paid) |
| SQL injection, XSS, rate limiting | WAF (managed rule groups, rate-based rules) |
| WAF and security group rules across many accounts | Firewall Manager |
| Threats in logs (crypto mining, malicious IPs) | GuardDuty |
| Software vulnerabilities (CVEs) | Inspector |
| PII in S3, public or unencrypted buckets | Macie |
| Investigate a finding's root cause | Detective |
| All findings in one place | Security Hub |
| Encryption keys (every use logged in CloudTrail) | KMS |
| Dedicated, single-tenant HSM | CloudHSM |
| Rotate database passwords automatically | Secrets Manager (Parameter Store has no rotation) |
| SSL/TLS certificates | Certificate Manager (free, auto-renews) |
| AWS's compliance reports, BAA | Artifact |
| Evidence about *your* usage for an audit | Audit Manager |
| Who made the API call (all accounts → organization trail) | CloudTrail |
| Settings history, rules, auto-remediation | Config |
| Metrics, logs, alarms | CloudWatch |
| Report abuse coming from AWS resources | Trust & Safety team |

- **Security group** = instance, stateful, allow-only; a new one has no inbound and all outbound · **NACL** = subnet, stateless, allow + deny; the default allows everything, a new custom one denies everything
- Penetration testing on many services needs **no prior approval** (DDoS simulations have separate rules)

## Compute (Day 3)
- **EC2** (IaaS) · **Lambda** (serverless, max 15 min, pay per request + duration) · **Fargate** (serverless containers, no time limit) · **ECS** (AWS containers) / **EKS** (Kubernetes) · **Beanstalk** (PaaS, instances still accessible) · **Lightsail** (simple server, fixed price) · **Batch**
- **Pricing:** On-Demand (short, unpredictable) · Standard RI (biggest discount, locked in) · Convertible RI (exchange family/OS) · EC2 Instance Savings Plan (one family, one Region) · Compute Savings Plan (anything, plus Fargate and Lambda) · **Spot** (up to 90% off, 2-minute notice, interruptible work only) · **Dedicated Host** (see sockets/cores → BYOL) · Dedicated Instance (no shared hardware, no visibility)
- Steady baseline + unpredictable peaks → commit for the baseline, On-Demand for the peaks. **Right-size first** (Compute Optimizer).
- **Auto Scaling:** dynamic · scheduled · predictive (ahead of known peaks) · **ELB:** ALB (HTTP/HTTPS, layer 7) · NLB (TCP/UDP, millions of requests/s) · GWLB (third-party appliances) · Classic (legacy). The load balancer stops sending to an unhealthy instance; Auto Scaling replaces it.

## Storage (Day 3)
- **EBS** = block, one AZ (move it: snapshot → new volume; snapshots live in S3) · **Instance store** = lost when the instance stops · **EFS** = NFS, Linux, shared · **FSx for Windows** = SMB + Active Directory · **S3** = objects, 11 nines, one Region
- **S3 classes:** Standard → Intelligent-Tiering (unknown pattern) → Standard-IA (about monthly) → One Zone-IA (re-creatable) → Glacier Instant Retrieval (quarterly, milliseconds) → Glacier Flexible Retrieval (minutes–hours) → **Deep Archive** (cheapest, 12–48 h)
- **Known pattern → lifecycle rules** · SSE-S3 encryption by default since 2023 · **Block Public Access** (account level) · **Object Lock compliance mode** = nobody can delete (governance mode = some can) · Versioning · Cross-Region Replication · **Transfer Acceleration** (fast uploads from far away) · S3 event → Lambda
- **Storage Gateway** (S3 File = NFS/SMB share · Volume · **Tape** = virtual tapes) · **DataSync** (online, scheduled) · **Snowball Edge** (offline) · **Transfer Family** (SFTP into S3) · **AWS Backup** (central backups)

## Databases (Day 4)
- **RDS** (managed SQL) · **Aurora** (6 copies in 3 AZs; Serverless; Global Database) · **DynamoDB** (NoSQL, serverless; global tables = writes in many Regions; **DAX** = microseconds) · **Redshift** (data warehouse) · **ElastiCache** (cache) · **Neptune** (graph) · **DocumentDB** (MongoDB) · Keyspaces (Cassandra) · Timestream (time series)
- **Multi-AZ** = availability, **not a backup** · **Read Replicas** = read performance · **Automated backups** → point-in-time recovery (up to 35 days) · **DMS + SCT** = migrate databases

## Networking (Day 4)
- **VPC** = one Region, all its AZs · **subnet** = one AZ · Internet gateway (internet) · NAT gateway (private → out) · Peering (**not transitive**) · Transit Gateway (hub) · **Gateway endpoint** (S3/DynamoDB, free) · PrivateLink · Flow Logs
- **Site-to-Site VPN** = encrypted, over the internet, quick to set up · **Direct Connect** = private line, consistent, takes weeks · Client VPN = laptops
- **CloudFront** = CDN (caching at the edge) · **Route 53** = DNS (simple, weighted, latency, failover, geolocation) · **Global Accelerator** = 2 static IPs, TCP/UDP, fast failover, no caching · **API Gateway** = API front door (throttling, API keys, Lambda)

## Management & integration (Day 5)
- **CloudFormation** = IaC (**StackSets** = many accounts and Regions) · **CDK** = IaC in Python/TypeScript · **Systems Manager** = patch fleets (**Session Manager** = no SSH; Parameter Store) · **Trusted Advisor** = best-practice checks (full set from Business up) · **Health Dashboard** = events affecting you · **Compute Optimizer** = right-size · **Service Catalog** = approved products · **CloudShell** = CLI in the browser
- **SQS** = queue (Standard; **FIFO** = exact order, exactly once) · **SNS** = pub/sub (**fan-out**: SNS → an SQS queue per consumer) · **EventBridge** = events, SaaS partners, schedules · **Step Functions** = multi-step workflows · **Amazon MQ** = ActiveMQ/RabbitMQ · **SES** = bulk email

## Analytics & AI (Day 5)
- **Athena** = SQL on S3 · **Kinesis Data Streams** = real time, many readers · **Data Firehose** = load streams into S3/Redshift · **Glue** = serverless ETL + Data Catalog · **EMR** = Hadoop/Spark · **QuickSight** = dashboards (now part of Amazon Quick) · **OpenSearch** = log search
- **SageMaker AI** = build and train your own models · **Bedrock** = foundation models (generative AI) through an API · **Amazon Q Business** = ready-made assistant on company data · **Q Developer** = coding help · **Rekognition** = images/video · **Textract** = scanned forms → text and tables · **Comprehend** = sentiment, language · **Translate** · **Transcribe** = speech → text · **Polly** = text → speech · **Lex** = chatbots · **Kendra** = enterprise search · **Personalize** = recommendations

## Billing (Day 4)
- Pay for **compute, storage, data OUT**. Data **IN is free**. Free services (you pay for what they create): IAM, VPC, CloudFormation, Beanstalk, Auto Scaling, Organizations
- **Pricing Calculator** = estimate before building · **Cost Explorer** = past costs + forecast + RI/SP recommendations · **Budgets** = alerts, incl. RI/SP utilization (**Budgets actions** can apply policies or stop instances) · **Cost Anomaly Detection** = ML finds spikes · **CUR** = most detailed · **Cost allocation tags** = must be **activated**
- **Consolidated billing:** one bill · the management account pays · combined volume discounts · RI/SP discounts shared

## Support plans (Day 4): classic plans for the exam
- **Basic** (free: account and billing help, core Trusted Advisor) · **Developer** (email, business hours) · **Business** (cheapest with 24/7 phone, < 1 h production down, full Trusted Advisor) · **Enterprise On-Ramp** (pool of TAMs, < 30 min) · **Enterprise** (designated TAM, < 15 min, Concierge)
- **re:Post** = community · **Professional Services / Partners** = hire experts · **Marketplace** = buy third-party software · **Trust & Safety** = report abuse
- ⚠️ Real world: the new plans are Basic, Business Support+, Enterprise Support and Unified Operations (the old ones retire on 1 January 2027). The exam uses the classic plans.
