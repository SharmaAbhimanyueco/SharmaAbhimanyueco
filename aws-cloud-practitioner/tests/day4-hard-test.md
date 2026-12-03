# 🔥 Day 4 Hard Test: Databases, Networking, Billing & Support

**15 questions · 25 minutes · no notes.** Take it at the end of Day 4.

These questions are **harder than the real exam on purpose**. Several of them hinge on one detail (stateful or stateless, one Region or many, alert or action), so slow down on the wording.

**Scoring:** 11+ = strong · 8–10 = re-read the lesson sections behind your misses · below 8 = re-read sections 4.3, 4.6, 4.10 and the support plan table, plus the memory hooks, tonight. Log every miss in [my-mistakes.md](../my-mistakes.md).

---

**Q1.** A company needs a relational database that's compatible with MySQL. It wants AWS to keep six copies of the data across three Availability Zones automatically. Which service should it use?
- A) Amazon RDS for MySQL in a single AZ
- B) Amazon DynamoDB
- C) Amazon Aurora
- D) Amazon Redshift

**Q2.** A gaming company keeps player profiles in a NoSQL database. Players in North America, Europe and Asia must be able to read and write with low latency in their own Region, and changes must be copied between Regions automatically. What should the company use?
- A) Amazon RDS cross-Region Read Replicas
- B) Amazon DynamoDB global tables
- C) Amazon ElastiCache
- D) Amazon Aurora Global Database

**Q3.** An Amazon RDS database must (1) keep running automatically if its Availability Zone fails and (2) handle heavy reporting queries without slowing down the main database. Which TWO should the company use? (Choose TWO)
- A) Read Replicas for the reporting queries
- B) Amazon CloudFront in front of the database
- C) Automated backups
- D) A Multi-AZ deployment
- E) An instance store volume for the database

**Q4.** A retailer loads billions of rows of sales data every day. Hundreds of analysts run complex queries across years of history all day long, and they need consistently fast results. Which service is the BEST fit?
- A) Amazon RDS for PostgreSQL
- B) Amazon DynamoDB
- C) Amazon Aurora
- D) Amazon Redshift

**Q5.** A cloud engineer creates a new security group and doesn't add any rules. What traffic does it allow?
- A) All inbound and all outbound traffic
- B) No inbound and no outbound traffic
- C) No inbound traffic, and all outbound traffic
- D) All inbound traffic, and no outbound traffic

**Q6.** A custom network ACL has an inbound rule that allows HTTPS (port 443) from the internet. Its only outbound rule is the default "deny all". The security groups allow all the traffic the website needs. What happens when users visit the website?
- A) The responses are blocked, because network ACLs are stateless and return traffic must be allowed outbound
- B) It works, because network ACLs automatically allow return traffic
- C) It works, because the security groups override the network ACL
- D) Only users on IPv6 can reach the website

**Q7.** EC2 instances in a private subnet need to read objects from Amazon S3. The company doesn't want the traffic to go over the internet, and it doesn't want to pay for a NAT gateway. What should it use?
- A) An internet gateway
- B) A gateway VPC endpoint for S3
- C) AWS Direct Connect
- D) A NAT gateway in a public subnet

**Q8.** VPC A is peered with VPC B, and VPC B is peered with VPC C. Can instances in VPC A reach instances in VPC C?
- A) Yes, automatically, because traffic can pass through VPC B
- B) Yes, as long as the security groups in VPC B allow it
- C) Yes, but only for HTTPS traffic
- D) No. Peering isn't transitive: A needs its own peering connection with C, or the company can use AWS Transit Gateway

**Q9.** A multiplayer game uses UDP. Players around the world need consistently low latency. The game client must connect to two fixed (static) IP addresses that keep working even if traffic has to fail over to another Region. Which service should the company use?
- A) Amazon CloudFront
- B) Amazon Route 53 latency-based routing
- C) AWS Global Accelerator
- D) A Network Load Balancer in one Region

**Q10.** A company wants to send 10% of its users to a new version of its website and 90% to the current version, using DNS. Which Route 53 routing policy should it use?
- A) Weighted
- B) Latency-based
- C) Failover
- D) Geolocation

**Q11.** A company added a `Project` tag to all its AWS resources. However, it can't filter costs by `Project` in Cost Explorer, and the tag doesn't appear in its billing reports. What is the MOST likely reason?
- A) Tags work only on EC2 instances
- B) The tag hasn't been activated as a cost allocation tag in the Billing console
- C) Tracking costs by tag requires the Enterprise support plan
- D) Tags appear in billing data only after AWS Organizations is set up

**Q12.** When spending passes a set amount, a company wants AWS to automatically apply a restrictive IAM policy to a development account or stop specific EC2 instances. Which feature should it use?
- A) AWS Cost Explorer
- B) AWS Cost Anomaly Detection
- C) An Amazon CloudWatch billing alarm
- D) AWS Budgets actions

**Q13.** A company uses AWS Organizations with consolidated billing. Its finance account bought Reserved Instances but doesn't use all of them. Another account in the organization runs matching instances On-Demand. What happens?
- A) Nothing. Reserved Instances only ever apply to the account that bought them
- B) AWS refunds the unused Reserved Instance hours at the end of the month
- C) The unused Reserved Instance discount can automatically apply to the other account's matching usage
- D) The other account must buy its own Reserved Instances to get any discount

**Q14.** A company on the Developer support plan wants every AWS Trusted Advisor check (including the cost optimization checks) and 24/7 phone support from cloud support engineers. Using the classic support plans, what is the LEAST expensive way to get both?
- A) Upgrade to the Business support plan
- B) Upgrade to the Enterprise support plan
- C) Stay on Developer and switch on all checks in the Trusted Advisor console
- D) Stay on Developer and subscribe to AWS Shield Advanced

**Q15.** A company wants experienced experts to plan and carry out a large migration to AWS for it, as a paid engagement. Which option fits BEST?
- A) Post questions on AWS re:Post
- B) Ask the Technical Account Manager included in the Business support plan
- C) Run the AWS Trusted Advisor checks
- D) Engage AWS Professional Services or an AWS Partner

---

<details>
<summary><b>Answers + why each wrong option is wrong (only after you finish!)</b></summary>

**Q1 → C**
- ✅ C: Aurora automatically keeps six copies of your data across three AZs, and it's MySQL- and PostgreSQL-compatible.
- ✗ A: A single-AZ database has no copy in another AZ. (Multi-AZ adds a standby, but not six copies.)
- ✗ B: DynamoDB also copies data across AZs, but it's NoSQL, not MySQL-compatible.
- ✗ D: Redshift is a data warehouse for analytics.

**Q2 → B**
- ✅ B: Global tables are multi-Region and multi-active: every Region can read and write, and changes are copied automatically.
- ✗ A: Read Replicas are read-only, and RDS is relational, not NoSQL.
- ✗ C: ElastiCache is an in-memory cache, not the main database.
- ✗ D: The trap. Aurora Global Database is relational, and its other Regions are mainly for reads; writes are handled by one primary Region.

**Q3 → A, D**
- ✅ A: Read Replicas take the reporting (read) traffic away from the main database.
- ✅ D: Multi-AZ keeps a standby in another AZ and fails over automatically.
- ✗ B: CloudFront caches web content; it doesn't sit in front of databases.
- ✗ C: Backups let you restore data, but a restore isn't automatic failover, and it doesn't help performance.
- ✗ E: Instance store is temporary; its data is lost when the instance stops.

**Q4 → D**
- ✅ D: Redshift is a data warehouse, built for complex analytics on huge amounts of data.
- ✗ A: RDS is built for everyday transactions (orders, logins), not heavy analytics across billions of rows.
- ✗ B: DynamoDB is built for fast lookups by key, not complex analytical queries.
- ✗ C: The trap. Aurora is fast, but it's built for transactions too. Analytics on this scale = data warehouse = Redshift.

**Q5 → C**
- ✅ C: A new security group has no inbound rules (nothing can come in) and one outbound rule that allows everything out.
- ✗ A: Inbound traffic must be allowed explicitly.
- ✗ B: Outbound traffic is allowed by default.
- ✗ D: This is backwards.
- 💡 Compare: the *default* network ACL allows everything in and out, but a new *custom* network ACL denies everything until you add rules.

**Q6 → A**
- ✅ A: Network ACLs are stateless. Each direction is checked on its own, so the replies need an outbound rule.
- ✗ B: That describes security groups (stateful), not network ACLs.
- ✗ C: Traffic must pass both layers; neither one overrides the other.
- ✗ D: IPv6 has nothing to do with it.

**Q7 → B**
- ✅ B: A gateway endpoint gives private access to S3 (and DynamoDB) over the AWS network, at no extra charge.
- ✗ A: An internet gateway is the door to the public internet, which is what the company wants to avoid.
- ✗ C: Direct Connect links your own data center to AWS, but these instances are already in AWS.
- ✗ D: A NAT gateway charges by the hour and per GB, which the company wants to avoid.

**Q8 → D**
- ✅ D: Peering connects exactly two VPCs. To connect many VPCs through one hub, use Transit Gateway.
- ✗ A, B, C: Peering never passes traffic through a VPC in the middle, whatever the rules or ports.

**Q9 → C**
- ✅ C: Global Accelerator gives you two static IP addresses, carries TCP and UDP traffic over AWS's global network, and fails over between Regions quickly.
- ✗ A: The trap. CloudFront caches web (HTTP/HTTPS) content; it doesn't carry UDP game traffic or give you static IPs.
- ✗ B: DNS routing gives no static IP addresses, and failover is slower because DNS answers get cached.
- ✗ D: A Network Load Balancer lives in one Region; it can't fail over to another Region by itself.

**Q10 → A**
- ✅ A: Weighted routing splits traffic using the percentages you set, which is handy for testing a new version.
- ✗ B: Latency-based routing sends each user to the Region with the lowest latency.
- ✗ C: Failover routing sends traffic to a backup only when the main site is unhealthy.
- ✗ D: Geolocation routing decides by the user's country or continent.

**Q11 → B**
- ✅ B: Tags you create must be activated as cost allocation tags before they appear in cost tools and reports. It can take up to 24 hours after activation.
- ✗ A: Most AWS resources can be tagged.
- ✗ C: Tags have nothing to do with support plans.
- ✗ D: A single account can use cost allocation tags too.

**Q12 → D**
- ✅ D: Budgets actions can apply an IAM policy or SCP, or stop specific EC2 or RDS instances, when a budget threshold is crossed.
- ✗ A: Cost Explorer analyzes and forecasts costs; it doesn't take action.
- ✗ B: Cost Anomaly Detection alerts you about unusual spending, but it doesn't apply restrictions.
- ✗ C: The trap. A billing alarm only sends a notification; it can't apply policies or stop instances by itself.

**Q13 → C**
- ✅ C: With consolidated billing, Reserved Instance and Savings Plans discounts are shared across the organization's accounts by default. The management account can turn sharing off.
- ✗ A: Only true if sharing has been turned off.
- ✗ B: AWS doesn't refund unused reservations.
- ✗ D: Sharing makes this unnecessary.

**Q14 → A**
- ✅ A: Business is the cheapest classic plan with the full set of Trusted Advisor checks and 24/7 phone support.
- ✗ B: Enterprise includes both, but it costs much more.
- ✗ C: On Basic and Developer, only the core checks are available; you can't switch the rest on.
- ✗ D: Shield Advanced is DDoS protection; it doesn't unlock Trusted Advisor checks or phone support.
- ⚠️ Real world vs exam: AWS retires the Developer, Business and Enterprise On-Ramp plans on 1 January 2027, and the new lineup is Basic, Business Support+, Enterprise Support and Unified Operations. The exam is still built on the classic plans.

**Q15 → D**
- ✅ D: AWS Professional Services and AWS Partners (consulting firms) are hired to plan the work and do it with you.
- ✗ A: re:Post is free community Q&A; nobody does the migration for you.
- ✗ B: The trap. The Business plan has no TAM (Enterprise On-Ramp and Enterprise do), and a TAM advises you rather than doing the migration.
- ✗ C: Trusted Advisor checks resources you already have against best practices.

</details>
