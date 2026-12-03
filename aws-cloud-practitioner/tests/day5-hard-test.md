# 🔥 Day 5 Hard Test: Remaining Services

**12 questions · 15 minutes · no notes.** Take it after Day 5's lesson and scenario round, before Mock A.

These questions are **harder than the real exam on purpose**: most of them put two services that sound alike next to each other. Today's services are "recognize-level", so the skill being tested is telling neighbours apart.

**Scoring:** 9+ = strong · 7–8 = re-read the tables behind your misses before Mock A · below 7 = re-read Part A of [Day 5](../day5-other-services-and-mock.md) (20 minutes), then start Mock A. Log every miss in [my-mistakes.md](../my-mistakes.md).

---

**Q1.** When a customer places an order, three separate systems (billing, shipping and analytics) must each get their own copy of the order message. Each system must process messages at its own pace, and no message may be lost if one system is busy or briefly down. What should the company use?
- A) One Amazon SQS queue that all three systems read from
- B) An Amazon SNS topic that sends each message to a separate SQS queue for each system
- C) Amazon SES, to email each order to the three systems
- D) An Amazon SNS topic that each system subscribes to directly over HTTP

**Q2.** A company wants to run a Lambda function every night at 2 AM. It also wants another function to run automatically whenever an EC2 instance changes to the "stopped" state. Which service handles both?
- A) Amazon SQS
- B) Amazon SNS
- C) AWS Step Functions
- D) Amazon EventBridge

**Q3.** An online store's order process has several steps: check stock, charge the card, then arrange shipping. Each step needs retries and error handling, and the team wants a visual view of where every order is in the process. Which service should it use?
- A) AWS Step Functions
- B) Amazon SQS
- C) Amazon EventBridge
- D) AWS CloudFormation

**Q4.** Thousands of sensors send readings every second. Several different applications need to read and process the same stream of readings in real time. Which service should the company use?
- A) Amazon SQS
- B) Amazon Data Firehose
- C) Amazon Kinesis Data Streams
- D) AWS Glue

**Q5.** A company has thousands of messy CSV files in S3. It needs to clean them, convert them into one consistent format, and record their structure in a central data catalog so other tools can query them, all without managing servers. Which service should it use?
- A) Amazon Athena
- B) AWS Glue
- C) Amazon QuickSight
- D) Amazon Kinesis Data Streams

**Q6.** Business analysts want to run SQL directly on files in S3, without loading them into a database, and share interactive dashboards with managers. Which TWO services should they use? (Choose TWO)
- A) Amazon QuickSight
- B) Amazon RDS
- C) AWS Glue
- D) Amazon CloudWatch dashboards
- E) Amazon Athena

**Q7.** An insurance company wants to automatically pull names, policy numbers and tables out of thousands of scanned claim forms. Which service should it use?
- A) Amazon Rekognition
- B) Amazon Comprehend
- C) Amazon Transcribe
- D) Amazon Textract

**Q8.** A support team receives customer emails in many languages. It wants to detect each email's language and whether the customer is happy or angry, and translate every email into English. Which TWO services should it use? (Choose TWO)
- A) Amazon Polly
- B) Amazon Comprehend
- C) Amazon Lex
- D) Amazon Translate
- E) Amazon Transcribe

**Q9.** A bank's data scientists want to build, train and deploy their own fraud-detection model using the bank's historical transaction data. Which service should they use?
- A) Amazon SageMaker AI
- B) Amazon Bedrock
- C) Amazon Rekognition
- D) Amazon Comprehend

**Q10.** A company wants a ready-made generative AI assistant that employees can ask questions about the company's own documents and data (in sources like S3, SharePoint and Salesforce), without building or training anything. Which service fits BEST?
- A) Amazon SageMaker AI
- B) Amazon Bedrock
- C) Amazon Q Business
- D) Amazon Lex

**Q11.** A company must deploy the same networking and security setup, from one template, to 10 AWS accounts in 3 Regions, and manage it all centrally. Which option should it use?
- A) AWS Elastic Beanstalk
- B) AWS CloudFormation StackSets
- C) AWS Config
- D) AWS Service Catalog

**Q12.** Administrators need shell access to EC2 instances. The security team wants no inbound SSH port open, no SSH keys to manage, and a log of every session. Which option meets all these requirements?
- A) AWS Systems Manager Session Manager
- B) A bastion host with SSH open only to the office's IP range
- C) AWS CloudShell
- D) SSH keys stored in AWS Secrets Manager

---

<details>
<summary><b>Answers + why each wrong option is wrong (only after you finish!)</b></summary>

**Q1 → B**
- ✅ B: This is the "fan-out" pattern. SNS copies each message to every subscriber, and each system's own SQS queue holds the messages until that system is ready.
- ✗ A: The trap. In a single queue, each message goes to only one consumer, so each system would see only some of the orders.
- ✗ C: SES sends email to people; it isn't how systems pass messages to each other.
- ✗ D: SNS pushes each message right away and retries only for a limited time. It isn't a queue, so a system that's busy or down for a while can miss messages.

**Q2 → D**
- ✅ D: EventBridge rules react to events from AWS services (such as an EC2 state change), and EventBridge can also run things on a schedule.
- ✗ A: SQS is a queue; it doesn't watch for events or run things on a schedule.
- ✗ B: SNS sends notifications to subscribers; it doesn't schedule anything or watch for EC2 state changes on its own.
- ✗ C: Step Functions runs the steps of a workflow, but something else has to start it.

**Q3 → A**
- ✅ A: Step Functions orchestrates multi-step workflows, with built-in retries, error handling and a visual view of each run.
- ✗ B: SQS passes messages between parts of an app, but it doesn't run steps in order or show progress.
- ✗ C: EventBridge routes events from one place to another; it doesn't manage the order of steps.
- ✗ D: CloudFormation creates infrastructure; it doesn't run business processes.

**Q4 → C**
- ✅ C: Kinesis Data Streams collects real-time streaming data, and several applications can read the same stream at the same time.
- ✗ A: In SQS, each message is processed by one consumer and then deleted, so the apps couldn't all see every reading.
- ✗ B: The trap. Firehose loads streaming data into destinations such as S3 or Redshift. It isn't for several of your own apps to process the stream in real time.
- ✗ D: Glue prepares and transforms data (ETL); it isn't for several apps to read a live stream.

**Q5 → B**
- ✅ B: Glue is serverless ETL (extract, transform, load), and it includes the Glue Data Catalog.
- ✗ A: The trap. Athena runs SQL on the files (and uses Glue's catalog to know their structure), but cleaning and converting the data is Glue's job.
- ✗ C: QuickSight builds dashboards.
- ✗ D: Kinesis handles real-time streams, not batches of files.

**Q6 → A, E**
- ✅ A: QuickSight builds interactive business intelligence (BI) dashboards.
- ✅ E: Athena runs SQL directly on files in S3, with no servers and no loading.
- ✗ B: RDS would mean loading the data into a database first.
- ✗ C: Glue prepares and catalogs data; it doesn't run the analysts' queries or build dashboards.
- ✗ D: The trap. CloudWatch dashboards show operational metrics (CPU, errors, latency), not business data.
- ⚠️ Real world vs exam: in late 2025 AWS made QuickSight part of a bigger product, Amazon Quick Suite (now called Amazon Quick). Exam questions may still say "QuickSight". It's the dashboards answer.

**Q7 → D**
- ✅ D: Textract extracts printed and handwritten text, form fields and tables from scanned documents.
- ✗ A: The trap. Rekognition analyzes images and video (objects, faces, unsafe content); it isn't built to pull form fields and tables out of documents.
- ✗ B: Comprehend understands text you already have (sentiment, key phrases); it can't read a scanned image.
- ✗ C: Transcribe turns speech into text.

**Q8 → B, D**
- ✅ B: Comprehend detects the language and the sentiment of a text.
- ✅ D: Translate translates text from one language to another.
- ✗ A: Polly turns text into speech.
- ✗ C: Lex builds chatbots.
- ✗ E: Transcribe turns speech into text, but these are written emails.

**Q9 → A**
- ✅ A: SageMaker AI is where you build, train and deploy your own machine learning models.
- ✗ B: The trap. Bedrock gives you ready-made foundation models for generative AI (text, chat, images). Training your own model on transaction data is SageMaker's job.
- ✗ C: Rekognition analyzes images and video.
- ✗ D: Comprehend analyzes text.

**Q10 → C**
- ✅ C: Amazon Q Business is a ready-made generative AI assistant that connects to company data sources and answers employees' questions.
- ✗ A: SageMaker AI is for building and training your own models.
- ✗ B: The trap. You *could* build an assistant like this on Bedrock, but you'd be building it yourself. The question asks for something ready-made.
- ✗ D: With Lex, you design the chatbot's conversations yourself; it doesn't answer questions from your documents out of the box.
- ⚠️ Real world vs exam: Amazon Q Business closed to new customers on 31 July 2026, and AWS now points customers to Amazon Quick. Exam questions written earlier still use "Amazon Q Business" for this.

**Q11 → B**
- ✅ B: StackSets deploy one CloudFormation template to many accounts and Regions in a single operation, and keep them all updated.
- ✗ A: Beanstalk runs web applications; it doesn't roll out networking and security setups to many accounts.
- ✗ C: Config records and checks configurations; it doesn't create resources.
- ✗ D: The trap. Service Catalog lets users launch approved products themselves; it isn't the tool for pushing one setup to many accounts and Regions at once.

**Q12 → A**
- ✅ A: Session Manager gives shell access from the browser or CLI through the Systems Manager agent. No inbound ports, no SSH keys, and every session can be logged.
- ✗ B: A bastion host still needs an open SSH port and SSH keys.
- ✗ C: The trap. CloudShell is a command line in your browser for running AWS CLI commands; it doesn't get you inside an instance without SSH.
- ✗ D: Storing keys safely is better, but you'd still have keys and an open SSH port.

</details>
