# CLF-C02 Last-Minute Cheat Sheet

## Cloud concepts
- **6 advantages:** variable expense · economies of scale · stop guessing capacity · speed and agility · no data centers · global in minutes
- **Region** (geography) → **AZs** (3+, separate data centers) → **Edge Locations** (CloudFront cache)
- High availability = **multi-AZ** · Disaster recovery = **multi-Region**
- **Outposts** = AWS in your data center · **Local Zones** = near cities · **Wavelength** = 5G
- **Well-Architected pillars:** Operational Excellence, Security, Reliability, Performance Efficiency, Cost Optimization, Sustainability
- **CAF perspectives:** Business, People, Governance | Platform, Security, Operations
- **7 Rs:** Rehost (lift and shift), Replatform, Refactor, Repurchase (SaaS), Retire, Retain, Relocate

## Security
- AWS = security **OF** the cloud · Customer = security **IN** the cloud (data, IAM, guest OS, SGs, encryption)
- Root user: MFA, no daily use. **Root-only:** change Support plan, close account, change root email
- **Roles** = temporary credentials · Least privilege · **Organizations SCPs** limit accounts
- **Identity Center** = SSO across accounts · **Cognito** = app customer logins

| Need | Service |
|---|---|
| DDoS | Shield (Standard free / Advanced paid) |
| SQL injection / XSS | WAF |
| Threat detection | GuardDuty |
| Vulnerability scan | Inspector |
| PII in S3 | Macie |
| Investigate root cause | Detective |
| Central findings | Security Hub |
| Encryption keys | KMS (dedicated hardware: CloudHSM) |
| Rotate passwords | Secrets Manager |
| SSL certificates | Certificate Manager |
| Compliance reports | Artifact |
| Who made the API call | CloudTrail |
| Config changes over time | Config |
| Metrics and alarms | CloudWatch |

- **Security Group** = instance, stateful, allow-only · **NACL** = subnet, stateless, allow + deny

## Compute
- **EC2** (IaaS) · **Lambda** (serverless, 15 min) · **Fargate** (serverless containers) · **ECS/EKS** (containers/Kubernetes) · **Beanstalk** (PaaS) · **Lightsail** (simple VPS) · **Batch**
- **On-Demand** = short/unpredictable · **RI / Savings Plans** = 1–3 yr steady (~72% off) · **Spot** = interruptible (~90% off) · **Dedicated Host** = licenses (BYOL)
- **Auto Scaling** = elasticity · **ELB** = distribute traffic (ALB L7, NLB L4)

## Storage
- **EBS** = block, one instance, one AZ · **Instance Store** = temporary · **EFS** = shared Linux file system · **FSx** = Windows/Lustre · **S3** = object, 11 nines
- S3 classes: Standard → Intelligent-Tiering (unknown pattern) → Standard-IA → One Zone-IA → Glacier Instant → Glacier Flexible → **Deep Archive (cheapest, 12–48h)**
- **Storage Gateway** = hybrid · **Snow Family** = offline transfer · **DataSync** = online transfer · **AWS Backup**

## Databases
- **RDS** (SQL, managed) · **Aurora** (AWS SQL, fast) · **DynamoDB** (NoSQL, serverless, ms latency) · **Redshift** (warehouse) · **ElastiCache** (cache) · **Neptune** (graph) · **DocumentDB** (MongoDB) · **Keyspaces** (Cassandra) · **Timestream** (time-series)
- RDS **Multi-AZ** = HA · **Read Replica** = read performance
- **DMS** = migrate DB · **SCT** = convert schema

## Networking
- **VPC**, subnets (public/private), **IGW** (internet), **NAT Gateway** (private → internet out), **Transit Gateway** (hub), **VPC Peering**, **PrivateLink**
- **Site-to-Site VPN** = encrypted over internet · **Direct Connect** = dedicated private line
- **CloudFront** = CDN · **Route 53** = DNS · **Global Accelerator** · **API Gateway**

## Management
- **CloudFormation** = IaC · **Systems Manager** = patch/manage fleets · **Trusted Advisor** = best-practice checks · **Health Dashboard** = events affecting you · **Compute Optimizer** = right-size · **Control Tower** = multi-account setup

## Integration · Analytics · AI
- **SQS** queue (decouple) · **SNS** notify (pub/sub) · **EventBridge** events · **Step Functions** workflows
- **Athena** SQL on S3 · **Kinesis** real-time streams · **Glue** ETL · **EMR** Hadoop/Spark · **QuickSight** dashboards
- **SageMaker AI** custom ML · **Bedrock** generative AI · **Q** AI assistant · **Rekognition** images · **Comprehend** sentiment · **Polly** text→speech · **Transcribe** speech→text · **Translate** · **Lex** chatbot · **Textract** documents · **Kendra** search · **Personalize** recommendations

## Billing
- Pay for **compute, storage, data OUT**. Data **IN is free**
- **Pricing Calculator** = estimate before building · **Cost Explorer** = analyze and forecast · **Budgets** = alerts · **CUR** = most detailed · **Cost allocation tags** · **Consolidated billing** = shared volume discounts
- Free Tier: Always free / 12 months / Trials

## Support plans
- **Basic** (free, no tech support) · **Developer** (email, business hours) · **Business** (24/7, prod down <1h, full Trusted Advisor) · **Enterprise On-Ramp** (pool of TAMs, <30 min) · **Enterprise** (designated TAM, <15 min, Concierge)
- **re:Post** community · **Professional Services / Partners** · **AWS IQ** freelancers · **Marketplace** third-party software
