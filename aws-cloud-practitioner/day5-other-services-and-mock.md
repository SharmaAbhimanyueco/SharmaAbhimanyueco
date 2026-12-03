# Day 5: Remaining Services (recognize-level) + Full Mock Exam

**Time:** about 3 hours, plus a 30-minute review later (tonight or tomorrow morning)

| Step | Time | Task |
|---|---|---|
| ⚡ Warm-up | 10 min | [Warm-up on Day 4](tests/warmup-day5.md) (8 questions) |
| 📖 Lesson | 35 min | Part A below. **Recognize, don't memorize deeply**: one line per service is enough |
| 🎯 Scenario round | 10 min | At the end of Part A |
| 🔥 Hard test | 15 min | [Day 5 hard test](tests/day5-hard-test.md) (12 questions) |
| 🏁 Mock A | 90 min | [Mock Exam A](tests/mock-exam-A.md): 65 questions, timed, no notes, just like the real thing |
| 📝 Mark | 20 min | Mark it and fill in its **score by day** table |
| 🔁 Later | 30 min | Read the explanation for **every** miss and log them in [my-mistakes.md](my-mistakes.md) |

Then apply the **go/no-go rule** at the bottom of this file.

---

## Part A: The remaining services 🟡

### 5.1 Management & governance
| Service | One-liner | Hook |
|---|---|---|
| **AWS CloudFormation** 🔴 | **Infrastructure as Code**: a template file (JSON/YAML) creates your resources the same way every time. **StackSets** deploy one template to many accounts and Regions at once | A recipe: same ingredients, same cake |
| **AWS Systems Manager** | Manage, **patch** and run commands on fleets of servers (EC2 + on-prem). **Session Manager** = shell access with **no SSH port and no keys**, every session logged. **Parameter Store** = stores settings and secrets (no automatic rotation) | "patch many servers", "no SSH" |
| **AWS Health Dashboard** | Shows AWS outages and events **affecting your account** | "scheduled maintenance on my resources" |
| **AWS Control Tower** | Sets up a secure multi-account environment automatically | "landing zone" |
| **AWS Service Catalog** | Company-approved list of things employees can launch | "approved products" |
| **AWS Well-Architected Tool** | Free review of a workload against the 6 pillars | |
| **AWS CDK** ⚪ | IaC using programming languages | |
| **Ways to use AWS** | **Console** (web), **CLI** (command line), **SDKs** (code), **CloudShell** (CLI in the browser) | |

### 5.2 Application integration: how parts of an app talk
> 📬 *Analogy:* **SQS** = a **to-do queue / mailbox**: one part drops a message, another picks it up later (decoupling). **SNS** = a **megaphone**: one message goes out to many subscribers at once.

| Service | One-liner | Hook |
|---|---|---|
| **Amazon SQS** | **Message queue**: decouples components. **Standard** = huge throughput, at-least-once delivery, best-effort order. **FIFO** = exact order, exactly-once processing | "decouple", "queue", "buffer", "in order" |
| **Amazon SNS** | **Pub/sub notifications**: email, SMS, push. **Fan-out**: SNS → one SQS queue per system, so each system gets its own copy | "notify", "subscribers", "fan-out" |
| **Amazon EventBridge** | Event bus: "when X happens, do Y", for AWS service events and **SaaS partner apps** (e.g., a help-desk tool). Also runs things on a **schedule** | "event-driven", "react to changes", "every night at 2 AM" |
| **AWS Step Functions** | Coordinates multi-step workflows | "orchestrate several Lambda functions" |
| **Amazon MQ** ⚪ | Managed ActiveMQ/RabbitMQ | "migrate existing message broker" |

### 5.3 Analytics
| Service | One-liner | Hook |
|---|---|---|
| **Amazon Athena** | **SQL queries directly on files in S3**, serverless | "query S3 with SQL", "no loading" |
| **Amazon Kinesis** | **Real-time streaming** data. With Kinesis Data Streams, several apps can read the same stream | "real-time", "clickstream", "IoT stream" |
| **Amazon Data Firehose** ⚪ | Delivers streaming data into S3/Redshift | |
| **AWS Glue** | Serverless **ETL**: prepare, clean and move data, plus a central **data catalog** | "extract, transform, load", "catalog" |
| **Amazon EMR** | Big data with Hadoop/Spark | "Hadoop", "Spark" |
| **Amazon QuickSight** | **Business intelligence dashboards**. (Now part of **Amazon Quick**; the exam may still say QuickSight) | "dashboards", "visualize" |
| **Amazon OpenSearch Service** ⚪ | Search and log analytics | |
| **AWS Lake Formation** ⚪ | Build a data lake | |

### 5.4 AI & machine learning (more common in recent exams)
> Remember them by the **sense** they replace:

| Service | Sense | What it does |
|---|---|---|
| **Amazon Rekognition** | 👁️ Eyes | Analyze **images and video** (faces, objects, unsafe content) |
| **Amazon Polly** | 🗣️ Mouth | **Text → speech** (Polly the parrot talks) |
| **Amazon Transcribe** | 👂 Ears | **Speech → text** (transcribe calls) |
| **Amazon Comprehend** | 🧠 Understanding | **Sentiment** and key phrases in text (NLP) |
| **Amazon Translate** | 🌐 | Translate languages |
| **Amazon Lex** | 💬 | Build **chatbots** (voice/text) |
| **Amazon Textract** | 📄 | **Extract text and data from scanned documents** |
| **Amazon Kendra** ⚪ | 🔎 | Intelligent enterprise search |
| **Amazon Personalize** ⚪ | 🎯 | **Recommendations** ("customers also bought") |
| **Amazon SageMaker AI** 🔴 | 🔬 | **Build, train and deploy your own ML models** |
| **Amazon Bedrock** 🔴 | ✨ | **Generative AI** with **foundation models** via API |
| **Amazon Q** | 🤖 | Ready-made generative AI **assistant**. **Q Business** = answers employees' questions from company data. **Q Developer** = helps developers write and fix code. ⚠️ Q Business closed to new customers in July 2026 (AWS now points to **Amazon Quick**), but exam questions still use the name |

> Hook: "custom model / data scientists" → **SageMaker**. "Generative AI / foundation models / LLM" → **Bedrock**. "Ready-made ability (see/hear/speak/read)" → the specific AI service.

### 5.5 Developer, end-user & other ⚪
| Service | One-liner |
|---|---|
| **CodeBuild / CodeDeploy / CodePipeline** | Build, deploy, automate release pipeline (CI/CD) |
| **AWS X-Ray** | Trace requests to debug distributed apps |
| **AWS Amplify** | Quickly build full-stack web/mobile apps |
| **Amazon WorkSpaces** | **Virtual desktops** in the cloud |
| **Amazon AppStream 2.0** | Stream **applications** to a browser |
| **Amazon Connect** | Cloud **contact center** |
| **Amazon SES** | Send bulk **email** |
| **AWS IoT Core** | Connect IoT devices |
| **AWS Marketplace** 🟡 | Buy third-party software that runs on AWS |

---

## 🧠 Memory hooks
- CloudFormation = IaC recipe. Systems Manager = patch fleets. Health Dashboard = events affecting *you*.
- **SQS = queue/mailbox (decouple). SNS = megaphone (notify).** EventBridge = events. Step Functions = workflows.
- Athena = SQL on S3. Kinesis = real-time. Glue = ETL. QuickSight = dashboards.
- Rekognition 👁️ · Polly 🗣️ · Transcribe 👂 · Comprehend 🧠 · Lex 💬 · Textract 📄
- SageMaker = custom ML. Bedrock = gen AI.
- **Fan-out** = SNS → an SQS queue per system. **FIFO** = exact order. EventBridge = events **and** schedules. StackSets = many accounts and Regions. Session Manager = no SSH.

---

## 🎯 Scenario round (do before the mock)

**S1.** An order system sometimes gets more orders than the processing servers can handle, and orders get lost. How can the company make sure no orders are lost while processing catches up?
A) Amazon SQS B) Amazon Kinesis C) AWS Step Functions D) Amazon SNS

**S2.** A company stores years of CSV log files in S3 and wants to run occasional SQL queries on them without setting up a database or servers. Which service?
A) Amazon RDS B) Amazon Redshift C) Amazon Athena D) AWS Glue

**S3.** A call center wants to convert recorded calls to text, then determine whether each customer was happy or upset. Which TWO services? (Choose TWO)
A) Amazon Lex B) Amazon Comprehend C) Amazon Rekognition D) Amazon Polly E) Amazon Transcribe

**S4.** A company wants its developers to build a chatbot that answers questions using a large language model, without training its own model. Which service is the BEST fit?
A) Amazon Textract B) Amazon Rekognition C) Amazon SageMaker AI D) Amazon Bedrock

**S5.** A company wants to create identical test, staging and production environments from the same template, every time. Which service?
A) Amazon CloudWatch B) AWS CloudFormation C) AWS Systems Manager D) AWS Config

<details>
<summary><b>Answers + why the others are wrong</b></summary>

**S1: A.** SQS holds messages in a queue until the processors are ready (decoupling + buffering).
- D ✗ SNS pushes notifications immediately; it doesn't hold work until consumers are ready.
- B ✗ Kinesis is for real-time streaming analytics; a queue is the classic answer for "don't lose orders".
- C ✗ Step Functions orchestrates steps; it doesn't buffer spikes.

**S2: C.** Athena = serverless SQL directly on S3.
- B ✗ Redshift means loading data into a warehouse cluster, which is more setup.
- A ✗ RDS is a database you'd have to load the data into.
- D ✗ Glue prepares and transforms data; it isn't for running ad-hoc queries.

**S3: B, E.** Transcribe (speech → text), then Comprehend (sentiment).
- D ✗ Polly does the reverse (text → speech). C ✗ Rekognition = images. A ✗ Lex = chatbots.

**S4: D.** Bedrock gives access to foundation models (generative AI) without training your own.
- C ✗ SageMaker is mainly for building and training *your own* models, which is more work. B, A ✗ are image and document services.

**S5: B.** Infrastructure as Code = CloudFormation.
- C ✗ manages existing servers. D ✗ records configuration. A ✗ monitors.
</details>

---

## 🔥 End of module: hard test, then Mock A

Take the **[Day 5 hard test](tests/day5-hard-test.md)** now: 12 questions, 15 minutes, no notes. Then take a 5-minute break and start **[Mock Exam A](tests/mock-exam-A.md)** (65 questions, 90 minutes).

---

## 🚦 Go / no-go rule (decide honestly)

| Mock A score | What to do |
|---|---|
| **49+ / 65 (75%+)** | ✅ **Go.** Keep your exam date. Review every miss before the exam. |
| **42–48** | 🟡 **Borderline.** Re-read the day file with the most misses (Mock A's score-by-day table tells you which), then take **[Mock B](tests/mock-exam-B.md)** (25 questions). **18+/25 → go.** Below 18 → move the exam 2–3 days later. |
| **Below 42** | 🔴 **Postpone 3–5 days.** Rescheduling is free if you do it at least 24 hours before your appointment. Re-study your two weakest days, retake both mocks, and send me your misses so I can re-teach those topics. |

> **Why only 75%?** These mocks are harder than the real exam on purpose, so 75% here suggests you'd score higher on the real thing, comfortably above the 700/1000 pass mark. For an independent check, also try AWS's free **official practice question set** on AWS Skill Builder.

## Night before the exam
- ✅ Read [cheat-sheet.md](cheat-sheet.md) once, plus your [my-mistakes.md](my-mistakes.md). **No new topics.**
- ✅ Optional, earlier in the evening: [Mock B](tests/mock-exam-B.md), if you haven't taken it yet. Then stop studying.
- ✅ Sleep 7+ hours. Sleep is when memory consolidates.
- ✅ Online exam: run the OnVUE system test, clear your desk, have your ID ready. Test center: arrive 30 minutes early.

## Exam morning
- ⚡ Take the **[exam-morning warm-up](tests/warmup-exam-morning.md)** (10 questions, 10 minutes) and read its "last reminders".
- 📄 Skim the [cheat sheet](cheat-sheet.md) and your [mistakes log](my-mistakes.md) one last time. Then stop: no new material.
