# 🔥 Day 1 Hard Test: Cloud Concepts

**15 questions · 25 minutes · no notes.** Take it at the end of Day 1, after the lesson, the recall quiz and the scenario round.

These questions are **harder than the real exam on purpose**. The options are close, and some questions need two steps of thinking. Struggling a little is normal, and it's exactly what makes the answers stick.

**Scoring:** 11+ = strong · 8–10 = re-read the lesson sections behind your misses · below 8 = re-read Day 1's 🔴 sections and memory hooks tonight. Log every miss in [my-mistakes.md](../my-mistakes.md).

---

**Q1.** After moving to AWS, a company's finance team notices two things. First, big hardware purchases have disappeared from the budget, replaced by monthly bills that go up and down with usage. Second, AWS lowered its price per GB of storage last year without the company doing anything. Which TWO advantages of cloud computing explain these? (Choose TWO)
- A) Stop guessing capacity
- B) Trade fixed expense for variable expense
- C) Increase speed and agility
- D) Benefit from massive economies of scale
- E) Go global in minutes

**Q2.** Which statement correctly describes the difference between high availability and fault tolerance?
- A) They mean the same thing in AWS
- B) High availability guarantees zero downtime, while fault tolerance allows short outages
- C) Fault tolerance means the system keeps running with no interruption when a component fails; high availability keeps downtime very low but may allow a brief interruption, such as during a failover
- D) High availability requires multiple Regions, while fault tolerance needs only one Availability Zone

**Q3.** Which requirement MOST clearly needs a deployment across more than one AWS Region, rather than just multiple Availability Zones?
- A) The application must keep running even if an entire AWS Region becomes unavailable
- B) The application must survive the failure of one data center
- C) Traffic must be spread across several EC2 instances
- D) The database needs a standby copy with automatic failover

**Q4.** A company is choosing a Region for a new application. All its customers are in Brazil, no law restricts where the data is stored, and the application depends on a newly launched AWS service. Which TWO factors should drive the decision? (Choose TWO)
- A) How many IAM users can be created in each Region
- B) Whether the new service is available in the Region
- C) Picking the Region with the most Availability Zones, wherever it is
- D) Proximity to customers, to reduce latency
- E) Which Region's country has the most edge locations

**Q5.** A film studio in Los Angeles needs single-digit-millisecond latency between its artists' workstations and AWS compute for rendering. It doesn't want to run its own data center, and the nearest Region is too far away. Which option fits BEST?
- A) AWS Outposts
- B) AWS Wavelength
- C) Amazon CloudFront
- D) AWS Local Zones

**Q6.** Which TWO statements about AWS edge locations are correct? (Choose TWO)
- A) Customers can launch any EC2 instance type directly in an edge location
- B) Amazon CloudFront uses them to cache content close to users
- C) They are another name for Availability Zones
- D) Each Region contains exactly one edge location
- E) Amazon Route 53 uses them to answer DNS queries with low latency

**Q7.** An architecture review recommends: "Automatically recover from failure, test your recovery procedures, and scale horizontally to increase aggregate availability." Which Well-Architected pillar do these recommendations come from?
- A) Reliability
- B) Operational Excellence
- C) Performance Efficiency
- D) Sustainability

**Q8.** Which TWO are design principles of the Cost Optimization pillar? (Choose TWO)
- A) Use serverless architectures
- B) Apply security at all layers
- C) Adopt a consumption model
- D) Anticipate failure
- E) Analyze and attribute expenditure

**Q9.** During a cloud adoption assessment, a company realizes it must manage cloud spending, measure the benefits of the migration, and manage project risks. Which AWS CAF perspective covers these capabilities?
- A) Business
- B) Operations
- C) Governance
- D) Platform

**Q10.** Which AWS CAF perspective includes capabilities such as observability, incident and problem management, and patch management?
- A) Security
- B) Operations
- C) Platform
- D) People

**Q11.** A company wants to move hundreds of VMware virtual machines to AWS quickly, without buying new hardware, converting the VMs, or changing its VMware-based operations. Which migration strategy is this?
- A) Rehost
- B) Replatform
- C) Refactor
- D) Relocate

**Q12.** An application depends on specialized on-premises hardware that can't be moved yet. The company plans to look at it again in two years. Which migration strategy applies for now?
- A) Retain
- B) Retire
- C) Repurchase
- D) Rehost

**Q13.** Before planning its migration, a company wants to automatically collect details about its on-premises servers, including CPU and memory use and which applications depend on each other. Which service should it use?
- A) AWS Application Migration Service
- B) AWS Application Discovery Service
- C) AWS Database Migration Service
- D) AWS Config

**Q14.** A company must migrate 500 TB of data within 2 weeks. Its only connection is a 1 Gbps internet link, and it can use at most half of it for the migration. What should it do?
- A) Use AWS DataSync over the existing internet connection
- B) Use S3 Transfer Acceleration
- C) Use several AWS Snowball Edge devices
- D) Order a new AWS Direct Connect connection and transfer over it

**Q15.** A CFO wants a data-driven business case for moving to AWS. The tool should automatically analyze the company's current on-premises servers and their actual utilization, then project what running them on AWS would cost. Which should the company use?
- A) AWS Cost Explorer
- B) AWS Budgets
- C) AWS Pricing Calculator
- D) Migration Evaluator

---

<details>
<summary><b>Answers + why each wrong option is wrong (only after you finish!)</b></summary>

**Q1 → B, D**
- ✅ B: Upfront hardware purchases (fixed) turned into pay-as-you-go bills (variable).
- ✅ D: AWS combines the usage of a huge number of customers, buys at massive scale, and passes the savings on as lower prices.
- ✗ A: About matching capacity to demand, not how you're billed or why prices fell.
- ✗ C: About how fast you can try new things.
- ✗ E: About deploying worldwide.

**Q2 → C**
- ✅ C: Fault tolerance = zero interruption. High availability = very little downtime, with a short pause allowed (for example, while a standby takes over).
- ✗ A: They're related but different.
- ✗ B: The two definitions are swapped.
- ✗ D: Both are usually built across multiple AZs. A single AZ can't survive an AZ failure.

**Q3 → A**
- ✅ A: Only a second Region protects you if a whole Region goes down. That's disaster recovery.
- ✗ B: Multiple AZs already survive a data-center failure, and cost less.
- ✗ C: A load balancer inside one Region does this.
- ✗ D: RDS Multi-AZ does this inside one Region.

**Q4 → B, D**
- ✅ B: Not every service is available in every Region, especially new ones.
- ✅ D: Users in Brazil get lower latency from a nearby Region.
- ✗ A: IAM is global; it doesn't depend on the Region.
- ✗ C: More AZs alone is no reason to pick a far-away Region.
- ✗ E: Edge locations serve CloudFront and Route 53 worldwide, whichever Region you pick.
- 💡 The four classic factors are compliance, proximity (latency), service availability and pricing. Compliance doesn't apply here because no law restricts where the data lives.

**Q5 → D**
- ✅ D: Local Zones put AWS compute in big cities like Los Angeles, close to users, with no data center of your own.
- ✗ A: Outposts are AWS racks installed in *your own* data center, which the studio doesn't want.
- ✗ B: Wavelength sits inside 5G mobile networks, for phones and connected devices.
- ✗ C: CloudFront delivers and caches content; it doesn't run rendering jobs for artists' workstations.

**Q6 → B, E**
- ✅ B: CloudFront caches content at edge locations.
- ✅ E: Route 53 answers DNS queries from edge locations.
- ✗ A: You don't launch EC2 instances in edge locations (that's Regions, Local Zones, Wavelength or Outposts).
- ✗ C: AZs are data centers inside a Region; edge locations are separate, far more numerous sites.
- ✗ D: There are hundreds of edge locations worldwide, not one per Region.

**Q7 → A**
- ✅ A: Recovering from failure, testing recovery and scaling horizontally are Reliability design principles.
- ✗ B: The trap. Operational Excellence also talks about failure ("anticipate failure", "learn from failures"), but it's about how you *run operations*. Automatic recovery is Reliability.
- ✗ C: About using resources efficiently.
- ✗ D: About environmental impact.

**Q8 → C, E**
- ✅ C: "Adopt a consumption model" means paying only for what you use.
- ✅ E: "Analyze and attribute expenditure" means knowing which team or workload spends what.
- ✗ A: The trap. Serverless often saves money, but "use serverless architectures" is a Performance Efficiency design principle.
- ✗ B: Security pillar.
- ✗ D: Operational Excellence pillar.

**Q9 → C**
- ✅ C: Governance covers cloud financial management, benefits management, risk management, and program and project management.
- ✗ A: The trap. Business is about strategy, portfolio and product decisions (*why* and *what* to move), not tracking spend and risk.
- ✗ B: Operations is about running workloads day to day.
- ✗ D: Platform is about building the technical environment.

**Q10 → B**
- ✅ B: Observability, incident and problem management, and patch management are Operations capabilities.
- ✗ A: Security covers identity, threat detection, data protection and *security* incident response. "Incident" appears in both, but patching and observability point to Operations.
- ✗ C: Platform covers architecture, engineering and CI/CD.
- ✗ D: People covers skills, culture and organization design.

**Q11 → D**
- ✅ D: Relocate moves VMware workloads as they are (for example, to VMware Cloud on AWS), with no new hardware and no conversion.
- ✗ A: The trap. Rehost moves servers onto EC2, which means converting each VM into an EC2 instance.
- ✗ B: Replatform includes small optimizations.
- ✗ C: Refactor means rewriting.

**Q12 → A**
- ✅ A: Retain = keep it where it is for now and revisit later.
- ✗ B: Retire = switch it off for good, but the app is still needed.
- ✗ C: Repurchase = switch to a SaaS product.
- ✗ D: Rehosting isn't possible yet because of the special hardware.

**Q13 → B**
- ✅ B: Application Discovery Service collects server details, utilization and dependencies to plan a migration.
- ✗ A: Application Migration Service *does* the lift-and-shift; it isn't the discovery and planning tool.
- ✗ C: DMS moves databases.
- ✗ D: AWS Config tracks AWS resource settings, not on-premises servers.
- ⚠️ Real world vs exam: AWS has closed Application Discovery Service and Migration Hub to new customers (Migration Hub on 7 November 2025) and now points them to a newer tool, AWS Transform. The exam's service list still names Application Discovery Service and Migration Hub, so pick them for "discover servers" and "track migrations".

**Q14 → C**
- ✅ C: Do the math: half of 1 Gbps ≈ 62.5 MB per second ≈ 5.4 TB per day ≈ 75 TB in two weeks, far short of 500 TB. Physical devices are the only way to meet the deadline.
- ✗ A: DataSync is limited by the same slow link.
- ✗ B: Transfer Acceleration speeds up long-distance uploads, but it can't go faster than the link itself.
- ✗ D: A new Direct Connect connection usually takes weeks to set up.
- ⚠️ Real world vs exam: AWS closed Snowball Edge to new customers in November 2025 (existing customers can still use it) and now points new customers to DataSync, AWS Data Transfer Terminal or partners. On the exam, "huge data + slow network + deadline" still means Snowball Edge.

**Q15 → D**
- ✅ D: Migration Evaluator analyzes your existing on-premises servers and their real utilization, then builds a business case with projected AWS costs.
- ✗ A: Cost Explorer analyzes AWS spending you already have.
- ✗ B: Budgets sends alerts about AWS spending.
- ✗ C: The trap. Pricing Calculator estimates an architecture *you describe by hand*; it doesn't analyze your current servers.

</details>
