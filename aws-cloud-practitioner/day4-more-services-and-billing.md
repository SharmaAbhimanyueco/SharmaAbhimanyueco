# Day 4: More Services + Billing, Pricing & Support (12%)

**Time:** 2.5–3 hours · **Goal:** recognize the "other" services by name, and master billing and support plans (easy marks!).

---

## Part A: Remaining technology services

### 4.1 Management & governance ⭐⭐
| Service | One-liner |
|---|---|
| **AWS CloudFormation** | **Infrastructure as Code** (IaC). Templates in JSON/YAML create resources |
| **AWS CDK** | IaC using programming languages (Python, TS) that becomes CloudFormation |
| **AWS Systems Manager** | Manage and patch fleets of EC2/on-prem servers. **Session Manager**, **Parameter Store** |
| **Amazon CloudWatch** | Metrics, logs, **alarms**, dashboards |
| **AWS CloudTrail** | API call history (audit) |
| **AWS Config** | Resource configuration history and compliance rules |
| **AWS Trusted Advisor** | Best-practice checks (cost, security, fault tolerance, performance, service limits, operational excellence) |
| **AWS Health Dashboard** | Status of AWS services and **events affecting your account** |
| **AWS Organizations** | Multi-account management + consolidated billing |
| **AWS Control Tower** | Automated multi-account landing zone |
| **AWS Service Catalog** | Approved catalog of products users can launch |
| **AWS License Manager** | Track software licenses |
| **AWS Compute Optimizer** | Recommends **right-sizing** of EC2, Lambda, EBS |

### Ways to access AWS
- **AWS Management Console** (web), **AWS CLI** (command line), **SDKs** (code), **AWS CloudShell** (browser-based CLI)

### 4.2 Application integration
| Service | One-liner | Hook |
|---|---|---|
| **Amazon SQS** | **Message queue**: decouples components | "decouple", "queue" |
| **Amazon SNS** | **Pub/sub notifications** (email, SMS, push) | "notify", "fan-out" |
| **Amazon EventBridge** | Event bus. Routes events between services and SaaS, plus schedules | "event-driven", "react to events" |
| **AWS Step Functions** | Orchestrate workflows (state machines) | "coordinate multiple Lambda steps" |
| **Amazon MQ** | Managed ActiveMQ/RabbitMQ | "migrate existing message broker" |

### 4.3 Analytics
| Service | One-liner |
|---|---|
| **Amazon Athena** | **SQL queries directly on S3** data, serverless |
| **Amazon Kinesis** | **Real-time streaming** data (clickstreams, IoT) |
| **Amazon Data Firehose** | Load streaming data into S3/Redshift |
| **AWS Glue** | **ETL** (extract, transform, load) and data catalog |
| **Amazon EMR** | Big data (Hadoop/Spark) |
| **Amazon QuickSight** | **BI dashboards** and visualizations |
| **Amazon OpenSearch Service** | Search and log analytics |
| **Amazon Redshift** | Data warehouse |
| **AWS Lake Formation** | Build a secure data lake |

### 4.4 AI / Machine Learning ⭐ (increasingly tested)
| Service | What it does | Hook |
|---|---|---|
| **Amazon SageMaker AI** | Build, train and deploy **your own ML models** | "data scientists", "custom model" |
| **Amazon Bedrock** | Access **foundation models / generative AI** via API | "generative AI", "LLM", "foundation models" |
| **Amazon Q** | Generative AI assistant for business and developers | "AI assistant" |
| **Amazon Rekognition** | **Image and video** analysis (faces, objects) | "images", "facial recognition" |
| **Amazon Comprehend** | **NLP**: sentiment, key phrases in text | "sentiment analysis" |
| **Amazon Polly** | **Text → speech** | "Polly the parrot talks" |
| **Amazon Transcribe** | **Speech → text** | "transcribe calls" |
| **Amazon Translate** | Language translation | |
| **Amazon Lex** | **Chatbots** (the tech behind Alexa) | "conversational interface" |
| **Amazon Textract** | **Extract text** and data from scanned documents | "scanned forms, PDFs" |
| **Amazon Kendra** | Intelligent enterprise **search** | |
| **Amazon Personalize** | **Recommendations** | "personalized recommendations" |
| **Amazon Forecast** | Time-series forecasting | |
| **Amazon Fraud Detector** | Detect online fraud | |

### 4.5 Developer tools, end-user & other services
| Service | One-liner |
|---|---|
| **AWS CodeCommit / CodeBuild / CodeDeploy / CodePipeline** | Source, build, deploy, CI/CD pipeline |
| **AWS X-Ray** | Trace and debug distributed apps |
| **AWS Amplify** | Build full-stack web/mobile apps quickly |
| **AWS AppSync** | Managed GraphQL APIs |
| **Amazon WorkSpaces** | Virtual **desktops** (DaaS) |
| **Amazon AppStream 2.0** | Stream desktop **applications** to browser |
| **Amazon Connect** | Cloud **contact center** |
| **Amazon SES** | Send **emails** at scale |
| **AWS IoT Core** | Connect IoT devices |
| **AWS Device Farm** | Test apps on real phones |
| **AWS Marketplace** | Buy third-party software that runs on AWS |
| **AWS Ground Station** | Satellite communication |

---

## Part B: Billing, Pricing & Support (12%, easy marks) ⭐⭐⭐

### 4.6 Pricing fundamentals
Three drivers of cost: **Compute**, **Storage**, **Data transfer OUT**.
- **Data transfer IN to AWS is free.** Data **out** to the internet costs money.
- Data transfer between AZs costs a little. Within the same AZ (private IP) is free.

**Free services** (you pay only for the resources they create): IAM, VPC, CloudFormation, Elastic Beanstalk, Auto Scaling, Organizations/consolidated billing.

**AWS Free Tier**: three types: **Always free** (e.g., Lambda 1M requests/month), **12 months free** (for new accounts), **Trials**.

### 4.7 Billing and cost tools ⭐⭐⭐
| Tool | Use it to | Hook |
|---|---|---|
| **AWS Pricing Calculator** | **Estimate** cost **before** you build | "estimate", "before deploying" |
| **AWS Cost Explorer** | **Visualize and analyze** past costs; forecast future usage | "analyze spending trends", "graphs" |
| **AWS Budgets** | Set **custom budgets** and get **alerts** when you exceed (or are forecast to exceed) them | "alert when cost exceeds" |
| **AWS Cost and Usage Report (CUR)** / Data Exports | **Most detailed** billing data (hourly, per-resource) | "most granular", "line items" |
| **AWS Billing Dashboard** | See current bill | |
| **Cost allocation tags** | Tag resources to track cost by department/project | "cost by department" |
| **AWS Cost Anomaly Detection** | ML spots unusual spending | "unexpected spend" |
| **Consolidated billing** (Organizations) | One bill for many accounts. **Volume discounts are shared**. Free | "multiple accounts, one bill" |

> Classic trap: **Pricing Calculator = future estimate.** **Cost Explorer = analyze actual and past cost.** **Budgets = alert.**

### 4.8 AWS Support plans ⭐⭐⭐ (memorize this table)

| | **Basic** | **Developer** | **Business** | **Enterprise On-Ramp** | **Enterprise** |
|---|---|---|---|---|---|
| Price | Free | From $29/mo | From $100/mo | From $5,500/mo | From $15,000/mo |
| Tech support | ❌ (only billing/account) | Email, business hours | **24/7** phone, email, chat | 24/7 | 24/7 |
| Trusted Advisor | Core checks | Core checks | **Full checks** | Full | Full |
| Fastest response | — | General <24h, impaired <12h | **Production down < 1 hour** | **Business-critical down < 30 min** | **Business-critical down < 15 min** |
| TAM (Technical Account Manager) | ❌ | ❌ | ❌ | **Pool of TAMs** | **Designated TAM** |
| Concierge Support Team (billing experts) | ❌ | ❌ | ❌ | ✅ | ✅ |
| Infrastructure Event Management | ❌ | ❌ | Extra fee | 1/yr | ✅ |

> Hooks:
> - "**Cheapest** plan with **24/7 phone** support / production down < 1h / full Trusted Advisor" → **Business**
> - "**Designated TAM**" or "**15 minute** response" → **Enterprise**
> - "Pool of TAMs", "30 minute" → **Enterprise On-Ramp**
> - "Only testing, email support in business hours" → **Developer**

*AWS has been reworking its support plans. Questions may use slightly different names, but the exam is built on the table above.*

### Other help resources
- **AWS re:Post**: community Q&A (replaced the forums)
- **AWS Knowledge Center**: FAQs
- **AWS Prescriptive Guidance**, **AWS Whitepapers**, **AWS Documentation**
- **AWS Professional Services** and **AWS Partner Network (APN)**: consulting partners help you build and migrate
- **AWS IQ**: hire AWS-certified freelancers
- **AWS Solutions Architects**: help design architecture
- **AWS Marketplace**: third-party software catalog

---

## 🧠 Memory hooks
- CloudFormation = IaC. Systems Manager = patch/manage fleets. Trusted Advisor = recommendations.
- SQS = queue (decouple). SNS = notify. EventBridge = events.
- Athena = SQL on S3. Kinesis = real-time streams. Glue = ETL. QuickSight = dashboards.
- SageMaker = custom ML. Bedrock = gen AI. Rekognition = images. Comprehend = sentiment. Polly = speak. Transcribe = listen. Lex = chatbot. Textract = documents.
- Calculator = estimate. Cost Explorer = analyze. Budgets = alert. CUR = most detailed.
- Data IN = free. Data OUT = paid.
- Business = 24/7 + 1h. Enterprise = TAM + 15 min.

---

## ✅ Self-check quiz

1. Which tool estimates monthly cost BEFORE deploying a new architecture?
   A) Cost Explorer B) AWS Pricing Calculator C) AWS Budgets D) CUR
2. A manager wants an email alert when monthly spending exceeds $500. Which tool?
   A) Cost Explorer B) AWS Budgets C) Trusted Advisor D) Pricing Calculator
3. Which support plan is the least expensive that includes 24/7 phone support?
   A) Developer B) Business C) Enterprise On-Ramp D) Basic
4. Which support plan includes a designated Technical Account Manager?
   A) Business B) Enterprise On-Ramp C) Enterprise D) Developer
5. Which service provisions resources using templates (Infrastructure as Code)?
   A) Elastic Beanstalk B) CloudFormation C) Systems Manager D) Config
6. A company wants to decouple application components using a message queue. Which service?
   A) SNS B) SQS C) Kinesis D) Step Functions
7. Which service runs SQL queries directly on data in S3 without loading it?
   A) Redshift B) Athena C) RDS D) Glue
8. Which service converts text into lifelike speech?
   A) Transcribe B) Polly C) Lex D) Comprehend
9. A company wants to build generative AI apps using foundation models through an API. Which service?
   A) SageMaker B) Bedrock C) Rekognition D) Kendra
10. Which AWS Organizations feature combines usage across accounts to get volume discounts?
    A) SCPs B) Consolidated billing C) Cost Explorer D) Tags
11. Which is generally FREE?
    A) Data transfer out to the internet B) Data transfer into AWS from the internet C) EBS storage D) NAT Gateway
12. Which service analyzes customer reviews for positive or negative sentiment?
    A) Comprehend B) Rekognition C) Translate D) Textract
13. Which tool provides the most detailed, line-item billing data?
    A) Billing dashboard B) Cost and Usage Report C) Budgets D) Pricing Calculator
14. Where can customers ask questions and get answers from the AWS community?
    A) AWS re:Post B) AWS Artifact C) AWS Marketplace D) Trusted Advisor
15. Which service sends notifications to many subscribers (email, SMS) at once?
    A) SQS B) SNS C) SES D) EventBridge

<details>
<summary><b>Answers</b></summary>

1. **B** 2. **B** 3. **B** 4. **C** 5. **B** 6. **B** 7. **B** 8. **B** 9. **B** 10. **B** 11. **B** 12. **A** 13. **B** 14. **A** 15. **B**

**Target: 13+/15.** Tonight: do the free **official AWS practice question set** on AWS Skill Builder.
</details>
