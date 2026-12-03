# 🎯 Mock Exam A: full length, harder than the real exam

**65 questions · 90 minutes · no notes · one sitting.** Take it on Day 5, after the Day 5 hard test. Set a timer, silence your phone, and treat it exactly like the real thing.

- The questions mix all four exam domains in roughly the real exam's proportions.
- It's **harder than the real exam on purpose**: more two-step scenarios and closer options. Expect to score a little lower here than you would on the real exam.
- There's no penalty for guessing, so answer every question. Flag the tough ones and come back to them.
- Write your answers on paper as you go (for example "1 C, 2 B D, 3 …"), then mark them with the key at the bottom.

**Target: 49+/65 (75%).** After marking, fill in the **score by day** table to see which lesson to re-read, then apply the go/no-go rule below the key.

---

**Q1.** A company runs EC2 instances from several instance families in two Regions, plus AWS Lambda functions and AWS Fargate tasks. It wants one 3-year commitment that lowers the cost of all of this, even when it changes instance types. Which option fits BEST?
- A) Standard Reserved Instances
- B) EC2 Instance Savings Plans
- C) Compute Savings Plans
- D) Spot Instances

**Q2.** A company runs its application on AWS Lambda. Under the shared responsibility model, which TWO are the company's responsibility? (Choose TWO)
- A) Patching the operating system the functions run on
- B) The security of the function code it writes
- C) Adding servers when traffic grows
- D) The IAM permissions given to each function
- E) Maintaining the physical hosts

**Q3.** A development team can now launch test environments in minutes, try an idea, and delete everything if the idea fails, instead of waiting weeks for hardware. Which advantage of cloud computing does this show?
- A) Benefit from massive economies of scale
- B) Trade fixed expense for variable expense
- C) Go global in minutes
- D) Increase speed and agility

**Q4.** Which statement about Amazon EBS snapshots is correct?
- A) They are stored in Amazon S3, and a new volume can be created from one in any AZ of the same Region
- B) They stay in the volume's Availability Zone and can only be restored there
- C) They are deleted automatically when the instance stops
- D) They can only be taken while the instance is stopped

**Q5.** A company has 40 AWS accounts in AWS Organizations. It wants the API activity of every account, including accounts created later, recorded automatically in one central S3 bucket. What should it set up?
- A) An organization trail in AWS CloudTrail, created from the management account
- B) AWS Config in each account
- C) An Amazon CloudWatch dashboard for each account
- D) Amazon GuardDuty in the management account only

**Q6.** Which TWO statements about Amazon VPC are correct? (Choose TWO)
- A) A VPC can span several AWS Regions
- B) A VPC can have subnets in every Availability Zone of its Region
- C) A subnet can span several Availability Zones
- D) Each subnet is in exactly one Availability Zone
- E) Every subnet automatically has a route to the internet

**Q7.** A company bought a Savings Plan. It wants an alert whenever its use of the plan (utilization) drops below 80%. Which service should it use?
- A) AWS Cost Explorer
- B) AWS Pricing Calculator
- C) AWS Budgets
- D) AWS Trusted Advisor

**Q8.** A company's mobile app needs sign-up and sign-in for millions of customers, including signing in with Google or Facebook accounts. Which service should it use?
- A) AWS IAM Identity Center
- B) An IAM user for each customer
- C) AWS Directory Service
- D) Amazon Cognito

**Q9.** Before migrating 300 servers, a company wants to (1) collect server details and dependencies automatically and (2) track the progress of every migration in one place. Which TWO services fit these needs? (Choose TWO)
- A) AWS Database Migration Service
- B) AWS Application Discovery Service
- C) AWS Snowball Edge
- D) AWS Migration Hub
- E) AWS Pricing Calculator

**Q10.** At 3:05 PM, a developer accidentally deletes important rows from an Amazon RDS database that runs in a Multi-AZ deployment. How can the company get the data back as it was at 3:00 PM?
- A) Fail over to the Multi-AZ standby, which still has the deleted rows
- B) Promote a Read Replica, which keeps an older copy of the data
- C) Ask AWS Support to undo the change
- D) Use point-in-time recovery to restore the database as it was at 3:00 PM

**Q11.** A company is preparing for an audit. It wants to collect evidence about its own use of AWS continuously and automatically, and map it to a compliance framework such as PCI DSS or GDPR. Which service should it use?
- A) AWS Audit Manager
- B) AWS Artifact
- C) AWS CloudTrail
- D) AWS Trusted Advisor

**Q12.** A website runs on EC2 instances behind an Application Load Balancer in one Region. Users on other continents complain that images and videos load slowly. What is the MOST effective solution with the LEAST effort?
- A) Copy the whole application to a Region on every continent
- B) Move to larger EC2 instances
- C) Set up AWS Direct Connect
- D) Put Amazon CloudFront in front of the load balancer

**Q13.** Which TWO are AWS best practices for the root user? (Choose TWO)
- A) Turn on MFA for the root user
- B) Use the root user for everyday administration
- C) Create access keys for the root user to use in scripts
- D) Don't create root user access keys, and delete any that exist
- E) Share the root password with the whole operations team for emergencies

**Q14.** A new relational application has unpredictable, spiky traffic and sits idle for hours at a time. The company wants a MySQL-compatible database that scales its capacity up and down automatically, without choosing instance sizes. Which option fits BEST?
- A) Amazon Aurora Serverless
- B) Amazon RDS for MySQL on a large instance
- C) Amazon Redshift
- D) Amazon DynamoDB

**Q15.** Which TWO are benefits of consolidated billing in AWS Organizations? (Choose TWO)
- A) Each account gets a free support plan upgrade
- B) One bill for all the accounts in the organization
- C) Every account can see every other account's resources
- D) Usage is combined across accounts, so volume pricing tiers are reached sooner
- E) Member accounts no longer need IAM

**Q16.** A design review recommends: use managed services instead of building complex technology yourself (democratize advanced technologies), deploy to multiple Regions in minutes, and use serverless architectures. Which Well-Architected pillar do these recommendations come from?
- A) Operational Excellence
- B) Reliability
- C) Performance Efficiency
- D) Cost Optimization

**Q17.** A company wants to run Docker containers but doesn't want to provision or manage any EC2 instances or server clusters. Which option should it use?
- A) Amazon ECS on EC2 instances that the company manages
- B) Amazon ECS with AWS Fargate
- C) Amazon Lightsail
- D) AWS Elastic Beanstalk on a single EC2 instance

**Q18.** A company stores millions of files in S3 and worries that some contain credit card numbers and personal data. It also wants to find buckets that are public or unencrypted. Which service should it use?
- A) Amazon GuardDuty
- B) Amazon Inspector
- C) Amazon Macie
- D) AWS Shield

**Q19.** A bank wants a conversational chatbot on its website and phone line that understands what customers type or say and helps them check their balances. Which service is used to build the chatbot?
- A) Amazon Polly
- B) Amazon Transcribe
- C) Amazon Lex
- D) Amazon Comprehend

**Q20.** A company must move 200 on-premises servers to AWS within 3 months, before its data center lease ends. There's no time to change the applications. Which strategy and service fit BEST?
- A) Rehost, using AWS Application Migration Service
- B) Refactor, rewriting each application for AWS Lambda
- C) Repurchase, replacing each application with a SaaS product
- D) Replatform, moving every database to Amazon RDS first

**Q21.** A company plans to move a three-tier application to AWS. Before migrating, the finance team wants an estimate of the monthly cost of the EC2 instances, the RDS database and data transfer, to share with management. Which tool should it use?
- A) AWS Cost Explorer
- B) AWS Budgets
- C) AWS Cost and Usage Report
- D) AWS Pricing Calculator

**Q22.** A company with 30 AWS accounts wants to apply the same AWS WAF rules and security group policies across all of them automatically, including accounts added later. Which service should it use?
- A) AWS Shield Standard
- B) Amazon GuardDuty
- C) AWS Firewall Manager
- D) Network ACLs in each VPC

**Q23.** On-premises applications need to save files over NFS or SMB. The company wants those files stored as objects in Amazon S3, with recently used files cached locally for fast access. Which service should it use?
- A) Amazon EFS
- B) AWS DataSync
- C) AWS Snowball Edge
- D) AWS Storage Gateway (S3 File Gateway)

**Q24.** Which TWO statements about AWS Key Management Service (AWS KMS) are correct? (Choose TWO)
- A) It creates and manages encryption keys, and many AWS services such as S3 and EBS use it
- B) It gives each customer a dedicated, single-tenant hardware security module
- C) It stores database passwords and rotates them automatically
- D) Every use of a KMS key is recorded in AWS CloudTrail
- E) It issues SSL/TLS certificates for websites

**Q25.** A company transfers several terabytes a day between its data center and AWS. It needs consistent network performance and doesn't want the traffic to go over the public internet. Which service should it use?
- A) AWS Direct Connect
- B) AWS Site-to-Site VPN
- C) Amazon CloudFront
- D) S3 Transfer Acceleration

**Q26.** A company stores customer data in an S3 bucket in the eu-central-1 (Frankfurt) Region. Which statement about this data is true?
- A) AWS automatically copies it to every Region for durability
- B) AWS copies it to the United States for backup
- C) It stays in eu-central-1 unless the company chooses to copy or move it
- D) It's stored at edge locations near the customers

**Q27.** A developer accidentally pushes an IAM user's access keys to a public code repository. What should the company do FIRST?
- A) Remove the IAM user's console password
- B) Turn on MFA for the IAM user
- C) Make the code repository private
- D) Deactivate the exposed access keys, then delete them and create new ones if needed

**Q28.** A company runs its website in us-east-1 and keeps a standby copy in us-west-2. It wants DNS to send all users to us-west-2 automatically if the main site fails its health checks. Which Route 53 routing policy should it use?
- A) Weighted
- B) Failover
- C) Geolocation
- D) Simple

**Q29.** Which TWO can AWS Cost Explorer do? (Choose TWO)
- A) Forecast future costs based on past usage
- B) Stop EC2 instances automatically when a budget is exceeded
- C) Recommend Reserved Instance and Savings Plans purchases based on past usage
- D) Estimate the cost of an architecture that hasn't been built yet
- E) Provide 24/7 billing support by phone

**Q30.** A security team wants to find every S3 bucket, IAM role and KMS key in its account that is shared with an outside party, such as another AWS account or the public. Which service should it use?
- A) IAM Access Analyzer
- B) Amazon Inspector
- C) AWS Trusted Advisor
- D) Amazon Detective

**Q31.** A company already owns Microsoft SQL Server licenses that it has paid for. When it moves to AWS, how can it keep its costs down?
- A) Use license-included instances, which are always the cheapest option
- B) Bring its own licenses (BYOL) where the license terms allow, for example on Dedicated Hosts
- C) Licenses can't be used on AWS, so it must buy new ones
- D) Ask AWS Support to transfer the licenses into the AWS account

**Q32.** A company moves all its servers from its own data center to AWS. Which costs does it NO LONGER pay directly?
- A) Charges for data transferred out to the internet
- B) Charges for the EC2 instances it runs
- C) Its developers' salaries
- D) Power, cooling and floor space for servers

**Q33.** A company wants to protect its web application from common attacks, such as those in the OWASP Top 10, as quickly as possible and without writing its own rules. What should it do?
- A) Subscribe to AWS Shield Advanced
- B) Add AWS managed rule groups to an AWS WAF web ACL
- C) Add deny rules to the security groups
- D) Turn on Amazon GuardDuty

**Q34.** Which action BEST supports the Sustainability pillar of the Well-Architected Framework?
- A) Buy extra EC2 capacity in advance in case demand grows
- B) Right-size instances and use managed services, so resources are well used
- C) Keep development environments running 24/7 so they're always ready
- D) Store several extra copies of every file in different Regions

**Q35.** A company needs to send order confirmations and monthly newsletters by email to millions of customers. Which service should it use?
- A) Amazon SNS
- B) Amazon SQS
- C) Amazon Connect
- D) Amazon SES

**Q36.** A startup on the Basic support plan has just launched its production application. It needs 24/7 phone access to cloud support engineers and a response within 1 hour when production is down, at the lowest cost. Which classic support plan should it choose?
- A) Business
- B) Developer
- C) Enterprise On-Ramp
- D) Enterprise

**Q37.** A company wants free public SSL/TLS certificates for the website on its Application Load Balancer, renewed automatically. Which service should it use?
- A) AWS KMS
- B) AWS Secrets Manager
- C) AWS CloudHSM
- D) AWS Certificate Manager (ACM)

**Q38.** A company needs to copy 50 TB of files from its on-premises NFS server to Amazon EFS over its fast network connection, then keep the two in sync every night. Which service should it use?
- A) AWS Snowball Edge
- B) AWS Storage Gateway (Tape Gateway)
- C) AWS DataSync
- D) S3 Transfer Acceleration

**Q39.** Which statement about the AWS Well-Architected Framework is correct?
- A) It's a paid service that automatically fixes your architecture
- B) It covers security only
- C) It applies only to workloads on EC2
- D) It describes best practices across six pillars, and the free Well-Architected Tool reviews workloads against them

**Q40.** Under the shared responsibility model, which controls does a customer fully inherit from AWS?
- A) Physical and environmental controls
- B) Patch management of the guest operating system
- C) Security group configuration
- D) Encryption of customer data

**Q41.** A banking app sends transactions through a message queue. Each transaction must be processed exactly once and in the exact order it was sent. Which option should it use?
- A) An Amazon SQS standard queue
- B) An Amazon SQS FIFO queue
- C) An Amazon SNS standard topic
- D) Amazon Data Firehose

**Q42.** A company is launching a global website. It wants users to reach the site through a custom domain name and to get images and videos from locations close to them. Which TWO services should it use? (Choose TWO)
- A) Amazon CloudFront
- B) AWS Direct Connect
- C) VPC peering
- D) Amazon Route 53
- E) AWS Site-to-Site VPN

**Q43.** How is AWS Lambda priced?
- A) Per hour for each function, whether or not it runs
- B) A fixed monthly price per function
- C) By the number of requests and how long each one runs, based on the memory you choose
- D) Per server the function runs on

**Q44.** A security team wants one place that gathers findings from GuardDuty, Inspector and Macie across its accounts and automatically checks the accounts against security best-practice standards. Which service should it use?
- A) AWS Security Hub
- B) Amazon Detective
- C) AWS Trusted Advisor
- D) AWS Config

**Q45.** A design review recommends: implement a strong identity foundation, maintain traceability, apply security at all layers, and keep people away from data. Which Well-Architected pillar are these from?
- A) Operational Excellence
- B) Security
- C) Reliability
- D) Sustainability

**Q46.** A company is building a mobile augmented-reality game. It needs ultra-low latency between players' phones on 5G networks and its application servers. Which AWS infrastructure option fits BEST?
- A) AWS Local Zones
- B) AWS Outposts
- C) Amazon CloudFront
- D) AWS Wavelength

**Q47.** An application on an EC2 instance needs to write objects to one specific S3 bucket, and nothing else. What is the BEST way to grant this?
- A) An IAM role for the instance with the AmazonS3FullAccess managed policy
- B) An administrator's access keys stored on the instance
- C) An IAM role for the instance with a policy that allows only `s3:PutObject` on that bucket
- D) A bucket policy that lets anyone write to the bucket

**Q48.** An application's traffic always rises sharply at 9 AM on weekdays. The company wants instances ready BEFORE the rush starts, not added after users notice slowness. What should it use?
- A) EC2 Auto Scaling with scheduled or predictive scaling
- B) EC2 Auto Scaling with CPU-based dynamic scaling only
- C) A larger Application Load Balancer
- D) Spot Instances

**Q49.** A company's finance team needs the most detailed billing data available, with line items for every resource and every hour, to load into its own analytics tools. What should it use?
- A) AWS Cost Explorer
- B) AWS Budgets
- C) AWS Cost and Usage Report (CUR)
- D) The monthly invoice PDF

**Q50.** In the AWS Cloud Adoption Framework (AWS CAF), which perspective focuses on building a scalable cloud environment, with capabilities such as platform architecture, platform engineering, and continuous integration and delivery (CI/CD)?
- A) Operations
- B) Platform
- C) Business
- D) Security

**Q51.** GuardDuty reports suspicious activity from an EC2 instance. The security team wants to investigate the root cause by visualizing the related activity over time, such as which IP addresses and users were involved. Which service should it use?
- A) Amazon Detective
- B) Amazon Inspector
- C) AWS Artifact
- D) Amazon Macie

**Q52.** A DynamoDB table is read millions of times per second. The company needs reads to drop from milliseconds to microseconds, without changing how the data is stored. What should it add?
- A) Amazon RDS Read Replicas
- B) Amazon CloudFront
- C) DynamoDB Accelerator (DAX)
- D) DynamoDB global tables

**Q53.** A company wants AWS Lambda functions to run automatically when things happen in its third-party SaaS applications, such as a new ticket in its help-desk software. Which service brings these SaaS events into AWS?
- A) Amazon SQS
- B) Amazon EventBridge
- C) Amazon SNS
- D) AWS Step Functions

**Q54.** A company uploads new objects to an S3 bucket without changing any encryption settings. What happens?
- A) They're stored unencrypted unless the company turns on encryption
- B) The upload fails until a KMS key is chosen
- C) They're encrypted with the company's own CloudHSM keys
- D) They're automatically encrypted at rest with S3 managed keys (SSE-S3)

**Q55.** A new administrator wants to run AWS CLI commands from the browser right away, without installing the CLI or setting up credentials on a laptop. Which option should they use?
- A) AWS CloudShell
- B) AWS Systems Manager Session Manager
- C) An AWS SDK
- D) Amazon WorkSpaces

**Q56.** A hospital must keep patient data inside its own building because of local regulations, but it wants to use the same AWS services, APIs and tools it uses in the cloud. Which option should it choose?
- A) AWS Local Zones
- B) AWS Outposts
- C) AWS Wavelength
- D) An AWS Region in the same country

**Q57.** A company on the Basic support plan has a question about a charge on its bill. What can it do?
- A) Nothing, because Basic includes no support of any kind
- B) Upgrade to Developer, because billing questions need a paid plan
- C) Open a case for account and billing help, which every plan includes
- D) Call its designated Technical Account Manager

**Q58.** Forty developers need the same permissions, and new developers join every month. What is the EASIEST way to manage their permissions?
- A) Attach the same policy to each developer's IAM user, one by one
- B) Create an IAM group with the policy and add each developer to it
- C) Share one IAM user among all the developers
- D) Give every developer the root user's credentials

**Q59.** A company's relational database runs on Amazon Aurora in us-east-1. It needs fast local reads for users in Europe and Asia, and the ability to recover in another Region within about a minute if us-east-1 fails. Which option fits BEST?
- A) Aurora Multi-AZ in us-east-1
- B) DynamoDB global tables
- C) Daily snapshots copied to another Region
- D) Aurora Global Database

**Q60.** A team defines its infrastructure and operations as code, makes small, frequent changes that can be reversed, and reviews every incident to learn from it. Which Well-Architected pillar is it following?
- A) Reliability
- B) Operational Excellence
- C) Performance Efficiency
- D) Security

**Q61.** An auditor asks for a list of all IAM users in the account, showing whether each one has MFA turned on and when their passwords and access keys were last used or changed. What can the administrator download?
- A) The IAM credential report
- B) An AWS Artifact report
- C) The AWS Cost and Usage Report
- D) AWS Config configuration history

**Q62.** Every time a user uploads a photo to an S3 bucket, the company wants a thumbnail created automatically, without running any servers. What should it do?
- A) Run a scheduled script on an EC2 instance that checks the bucket every minute
- B) Configure an S3 event notification that invokes an AWS Lambda function
- C) Use Amazon Lightsail to process the uploads
- D) Turn on S3 Transfer Acceleration

**Q63.** Which TWO affect the cost of using Amazon S3? (Choose TWO)
- A) How much data is stored, and in which storage class
- B) How many IAM users the account has
- C) The number of requests, and data transferred out to the internet
- D) How many Availability Zones the Region has
- E) Data uploaded into S3 from the internet

**Q64.** A German company's customers are all in Germany, and EU law requires its customer data to stay in the EU. Which TWO reasons make the Frankfurt (eu-central-1) Region a good choice? (Choose TWO)
- A) Low latency for customers in Germany
- B) It's the only Region that offers Amazon S3
- C) Keeping the data in the EU helps meet the data residency law
- D) Prices are the same in every Region
- E) IAM users can only be created in Frankfurt

**Q65.** A company wants its EC2 instances, its container images in Amazon ECR and its Lambda functions scanned automatically for known software vulnerabilities and unintended network exposure. Which service should it use?
- A) Amazon GuardDuty
- B) Amazon Macie
- C) Amazon Inspector
- D) AWS Shield Advanced

---

<details>
<summary><b>Answer key + explanations (only after you finish all 65!)</b></summary>

| # | Answer | Day | Why (and the trap) |
|---|---|---|---|
| 1 | C | 3 | Compute Savings Plans cover any instance family, size, OS and Region, plus Lambda and Fargate. Trap: an EC2 Instance Savings Plan is locked to one family in one Region, and RIs never cover Lambda or Fargate. |
| 2 | B, D | 2 | Serverless: AWS handles the OS, scaling and hardware. You own your code, your IAM permissions and your data. |
| 3 | D | 1 | Fast, cheap experiments = speed and agility. Trap: "trade fixed for variable expense" is about how you pay, not how fast you can try things. |
| 4 | A | 3 | Snapshots live in S3 at the Region level, which is how EBS data moves between AZs. They can be taken while the volume is in use, and they stay until you delete them. |
| 5 | A | 2 | An organization trail logs every member account, including new ones, into one bucket. Trap: Config records settings, not API calls. GuardDuty detects threats. |
| 6 | B, D | 4 | A VPC belongs to one Region and can use all of its AZs; each subnet sits in exactly one AZ. A subnet reaches the internet only through a route to an internet gateway. |
| 7 | C | 4 | Budgets can track Reserved Instance and Savings Plans utilization and coverage, and alert you. Trap: Cost Explorer shows utilization reports, but the threshold alert comes from Budgets. |
| 8 | D | 2 | Cognito = sign-up and sign-in for your app's customers, including social logins. Trap: IAM Identity Center is for employees signing in to AWS accounts and business apps. |
| 9 | B, D | 1 | Discovery Service collects server data and dependencies; Migration Hub tracks migrations in one place. (Real world: AWS has closed both to new customers in favour of AWS Transform. The exam still uses these names.) |
| 10 | D | 4 | Automated backups allow point-in-time recovery to any second in the retention period. Trap: Multi-AZ copies every change to the standby immediately, including the deletion. Multi-AZ is not a backup. |
| 11 | A | 2 | Audit Manager collects evidence from your own AWS use and maps it to frameworks. Trap: Artifact holds AWS's own reports and agreements, not evidence about your account. |
| 12 | D | 4 | CloudFront caches images and videos at edge locations near users worldwide. Trap: deploying to many Regions also helps, but it's far more work and cost for a caching problem. |
| 13 | A, D | 2 | Protect the root user with MFA and give it no access keys. Use it only for the few tasks that need it. |
| 14 | A | 4 | Aurora Serverless scales capacity automatically with demand, and it's MySQL-compatible. Trap: DynamoDB is serverless too, but it's NoSQL. |
| 15 | B, D | 4 | One bill, plus combined usage for volume discounts (and shared RI and Savings Plans discounts). Consolidated billing doesn't merge accounts or change their security. |
| 16 | C | 1 | These are Performance Efficiency design principles. Trap: "go global in minutes" is also a cloud advantage, but as a Well-Architected design principle it belongs to Performance Efficiency. |
| 17 | B | 3 | Fargate = serverless compute for containers. Trap: ECS on EC2 still means managing the instances. |
| 18 | C | 2 | Macie finds sensitive data (personal and financial) in S3, and flags public or unencrypted buckets. Trap: GuardDuty finds threats, not sensitive data. |
| 19 | C | 5 | Lex builds conversational chatbots for voice and text. Trap: Polly (text to speech) and Transcribe (speech to text) each do one job; neither is a chatbot. |
| 20 | A | 1 | Tight deadline + no changes = lift-and-shift (rehost), and Application Migration Service automates it. Refactoring and repurchasing take far longer. |
| 21 | D | 4 | Estimate before you build = Pricing Calculator. Trap: Cost Explorer only shows costs for resources that are already running. |
| 22 | C | 2 | Firewall Manager applies WAF, Shield Advanced and security group policies across all the accounts in an organization. Trap: WAF works resource by resource; Firewall Manager manages it centrally. |
| 23 | D | 3 | S3 File Gateway gives on-premises apps a local NFS/SMB file share whose files are stored in S3, with a local cache. Trap: DataSync copies data in transfers; it isn't a file share for apps to use. |
| 24 | A, D | 2 | KMS manages keys that many services use, and key use is logged in CloudTrail. A dedicated HSM is CloudHSM, passwords belong in Secrets Manager, and certificates come from ACM. |
| 25 | A | 4 | Direct Connect = dedicated private line with consistent performance. Trap: Site-to-Site VPN is encrypted, but it travels over the internet, so performance varies. |
| 26 | C | 1 | AWS doesn't move your data out of the Region you chose. You decide (for example, by turning on Cross-Region Replication). That's why choosing a Region matters for data residency laws. |
| 27 | D | 2 | Leaked keys must be made useless immediately. Making the repository private is too late, because the keys may already be copied. MFA protects console sign-in, not calls made with access keys. |
| 28 | B | 4 | Failover routing + health checks = active-passive. Trap: weighted routing splits traffic by percentage all the time. |
| 29 | A, C | 4 | Cost Explorer = past costs, forecasts and purchase recommendations. Stopping instances is a Budgets action. Estimating a new design is the Pricing Calculator. |
| 30 | A | 2 | Access Analyzer finds resources shared outside your account or organization. Trap: Trusted Advisor flags some open buckets, but Access Analyzer covers sharing across many resource types. |
| 31 | B | 1 | BYOL reuses licenses you've already paid for. Dedicated Hosts help when the license is tied to physical sockets or cores. License-included means paying for the license again in the hourly price. |
| 32 | D | 1 | In a TCO comparison, the cloud removes data center costs such as power, cooling, space and hardware refreshes. You still pay for what you use, including data transfer out. |
| 33 | B | 2 | WAF managed rule groups are ready-made rule sets, maintained by AWS, for common web attacks. Trap: Shield is for DDoS attacks, and security groups can't deny traffic or read web requests. |
| 34 | B | 1 | Sustainability = maximize utilization and use only what you need. Idle and over-sized resources waste energy. |
| 35 | D | 5 | SES (Simple Email Service) sends bulk and transactional email. Trap: SNS can send simple notification emails to subscribers, but not newsletters at scale. |
| 36 | A | 4 | Business = the cheapest classic plan with 24/7 phone support and a response within 1 hour when production is down. Developer is email only, in business hours. |
| 37 | D | 2 | ACM provides SSL/TLS certificates for load balancers and CloudFront and renews them automatically. Public ACM certificates cost nothing extra. |
| 38 | C | 3 | DataSync moves data online between on-premises storage and S3, EFS or FSx, and can run on a schedule. Trap: Snowball Edge is for when the network is too slow. |
| 39 | D | 1 | Six pillars of best practice, and the Well-Architected Tool in the console is free. It doesn't change your resources for you. |
| 40 | A | 2 | Inherited controls are handled entirely by AWS (physical and environmental). Patching is a shared control; security groups and data encryption are the customer's. |
| 41 | B | 5 | FIFO queues keep the exact order and process each message exactly once. Trap: standard queues deliver at least once, with best-effort ordering. |
| 42 | A, D | 4 | Route 53 = DNS for the domain name. CloudFront = content cached close to users. Both run at edge locations. |
| 43 | C | 3 | You pay per request and per millisecond of run time (scaled by memory), and nothing while the function isn't running. |
| 44 | A | 2 | Security Hub gathers security findings in one place and runs best-practice checks. Trap: Detective investigates the root cause of a finding; it doesn't collect them all. |
| 45 | B | 1 | Identity, traceability, security at all layers, keeping people away from data: all Security pillar design principles. |
| 46 | D | 1 | Wavelength puts AWS compute inside telecom providers' 5G networks. Trap: Local Zones are close to big cities, but phone traffic still has to leave the 5G network to reach them. |
| 47 | C | 2 | A role (temporary credentials) plus least privilege (only the action and bucket needed). Trap: a role with full S3 access is the right mechanism, but it grants far too much. |
| 48 | A | 3 | Scheduled scaling adds capacity at set times; predictive scaling learns daily patterns and scales ahead of them. Trap: dynamic scaling reacts after the load has already arrived. |
| 49 | C | 4 | CUR is the most detailed, line-by-line billing data, delivered to S3 (now part of AWS Data Exports). Trap: Cost Explorer gives charts and summaries. |
| 50 | B | 1 | Platform = architecture, engineering and CI/CD. Trap: Operations is about running and monitoring things once they're built. |
| 51 | A | 2 | Detective investigates and visualizes the root cause of security findings. GuardDuty finds the threat; Detective helps you dig into it. |
| 52 | C | 4 | DAX is an in-memory cache built for DynamoDB, giving microsecond reads. Trap: global tables copy data to other Regions; they don't make reads faster in one place. |
| 53 | B | 5 | EventBridge has partner event sources for SaaS apps and routes the events to targets such as Lambda. Trap: SNS sends notifications out; it doesn't receive events from SaaS partners. |
| 54 | D | 3 | Since January 2023, S3 encrypts every new object by default with SSE-S3. You can choose SSE-KMS instead if you need more control over the keys. |
| 55 | A | 5 | CloudShell is a browser-based shell, already signed in with your console credentials and with the CLI installed. Trap: Session Manager opens a shell on an EC2 instance. |
| 56 | B | 1 | Outposts = AWS infrastructure installed and managed in your own building. Trap: even a Region in the same country is outside the hospital's building. |
| 57 | C | 4 | Every plan, including Basic, includes customer service for account and billing questions. What Basic lacks is technical support. |
| 58 | B | 2 | Groups let you set permissions once for many users. Sharing one user breaks accountability, because you can't tell who did what. |
| 59 | D | 4 | Aurora Global Database copies data to other Regions (usually in under a second) for local reads and fast cross-Region recovery. Trap: Multi-AZ protects within one Region only. |
| 60 | B | 1 | Operations as code, small reversible changes and learning from failures are Operational Excellence design principles. Trap: Reliability also uses automation, but it's about recovering from failure. |
| 61 | A | 2 | The IAM credential report lists every user and the status of their passwords, access keys and MFA. Trap: Artifact holds AWS's compliance reports, not information about your users. |
| 62 | B | 3 | S3 can invoke Lambda on every upload: event-driven and serverless. Trap: checking from EC2 means a server to manage, plus delays. |
| 63 | A, C | 4 | S3 charges for storage (by class), requests and data transfer out. Data transfer in is free. |
| 64 | A, C | 1 | Proximity (latency) and compliance (data residency) are two of the four Region factors. Services and prices differ between Regions, and IAM is global. |
| 65 | C | 2 | Inspector continuously scans EC2, ECR images and Lambda for known vulnerabilities (CVEs) and network exposure. Trap: GuardDuty looks for active threats in logs, not unpatched software. |

### 📊 Score by day (fill this in)

Count your misses in each row. The day with the most misses is the lesson to re-read first.

| Day | Questions | Total | My misses |
|---|---|---|---|
| Day 1 · Cloud concepts | 3, 9, 16, 20, 26, 31, 32, 34, 39, 45, 46, 50, 56, 60, 64 | 15 | |
| Day 2 · Security | 2, 5, 8, 11, 13, 18, 22, 24, 27, 30, 33, 37, 40, 44, 47, 51, 58, 61, 65 | 19 | |
| Day 3 · Compute & storage | 1, 4, 17, 23, 38, 43, 48, 54, 62 | 9 | |
| Day 4 · Databases, networking, billing | 6, 7, 10, 12, 14, 15, 21, 25, 28, 29, 36, 42, 49, 52, 57, 59, 63 | 17 | |
| Day 5 · Other services | 19, 35, 41, 53, 55 | 5 | |

A "Choose TWO" question counts as correct only if both answers are right, just like on the real exam.

### 🚦 Go / no-go

| Mock A score | Decision |
|---|---|
| **49+ / 65** | ✅ **Go.** Keep your exam date. Review every miss tonight and log it in [my-mistakes.md](../my-mistakes.md). |
| **42–48** | 🟡 **Borderline.** Re-read the day with the most misses (about 1 hour), then take [Mock B](mock-exam-B.md). 18+/25 → go. Below 18 → reschedule by 2–3 days. |
| **Below 42** | 🔴 **Postpone 3–5 days.** Rescheduling is free at least 24 hours before your appointment. Re-study your two weakest days, then take Mock B. Send me your misses and I'll re-teach those topics. |

> Want an independent check? Take AWS's free **official practice question set** on AWS Skill Builder. It's closer to the real exam's difficulty than this mock.

</details>
