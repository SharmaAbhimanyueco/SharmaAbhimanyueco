# 🔥 Day 3 Hard Test: Compute & Storage

**15 questions · 25 minutes · no notes.** Take it at the end of Day 3. EC2 pricing and S3 storage classes come up again and again on the real exam.

These questions are **harder than the real exam on purpose**. Many of them have a "nearly right" option, so read every word of the question.

**Scoring:** 11+ = strong · 8–10 = re-read the lesson sections behind your misses · below 8 = re-read sections 3.2 (pricing) and 3.6 (S3) and the memory hooks tonight. Log every miss in [my-mistakes.md](../my-mistakes.md).

---

**Q1.** A company runs 10 EC2 instances around the clock, every day of the year. A few times a month, at unpredictable times, it needs up to 20 extra instances for a few hours, and that extra work can't be interrupted. What is the MOST cost-effective pricing approach?
- A) Buy Reserved Instances for all 30 instances
- B) Run all 30 instances On-Demand
- C) Cover the 10 always-on instances with a Savings Plan or Reserved Instances, and run the extra instances On-Demand
- D) Run all 30 instances as Spot Instances

**Q2.** A company wants the discount that comes with a 3-year commitment for its EC2 instances. It expects to switch to different instance families and operating systems as its application changes. Which option fits?
- A) Standard Reserved Instances
- B) Convertible Reserved Instances
- C) EC2 Instance Savings Plans
- D) Spot Instances

**Q3.** Which workload is the BEST fit for EC2 Spot Instances?
- A) A production database that must run continuously
- B) The only web server behind a customer-facing website
- C) A month-end payroll job that must finish by 9 AM and can't restart halfway
- D) A large image-rendering job that saves its progress regularly and can carry on if instances are taken away

**Q4.** A company's database software license is priced per physical CPU socket and core. To stay compliant, the company needs visibility into the sockets and cores of the physical server its instances run on. Which EC2 option should it use?
- A) Dedicated Hosts
- B) Dedicated Instances
- C) Reserved Instances
- D) Spot Instances

**Q5.** A containerized data-processing job runs for about 45 minutes each time. The team doesn't want to manage any servers or EC2 instances. Which option should it use?
- A) AWS Lambda
- B) Amazon EC2 with Auto Scaling
- C) Amazon ECS with AWS Fargate
- D) Amazon Lightsail

**Q6.** A team has a Java web application. It wants AWS to set up the servers, load balancing, scaling and health monitoring automatically, but it still wants to be able to see and change the underlying EC2 instances. Which service is the BEST fit?
- A) AWS Lambda
- B) AWS Elastic Beanstalk
- C) Amazon Lightsail
- D) AWS CloudFormation

**Q7.** A real-time multiplayer game uses UDP and must handle millions of requests per second with very low latency. Which load balancer should it use?
- A) Application Load Balancer
- B) Gateway Load Balancer
- C) Classic Load Balancer
- D) Network Load Balancer

**Q8.** Web servers run in an Auto Scaling group behind an Application Load Balancer, and the group is set to use the load balancer's health checks. One instance stops responding. Which TWO things happen? (Choose TWO)
- A) The load balancer stops sending traffic to that instance
- B) AWS Support is notified automatically and opens a case
- C) Auto Scaling replaces the unhealthy instance with a new one
- D) The whole Auto Scaling group is stopped to protect the application
- E) The instance's data is automatically copied to S3 Glacier

**Q9.** An EBS volume is attached to an EC2 instance in Availability Zone us-east-1a. The company needs the same data on a new instance in us-east-1b. What should it do?
- A) Detach the volume and attach it to the instance in us-east-1b
- B) Create a snapshot of the volume, then create a new volume from the snapshot in us-east-1b
- C) Turn on EBS Multi-AZ replication for the volume
- D) Move the data to an instance store volume, which can be attached in any AZ

**Q10.** A company must keep audit records for years. They are read about once a quarter, but when someone needs them, they must be available within milliseconds. Which storage class is the LOWEST cost for this?
- A) S3 Glacier Instant Retrieval
- B) S3 Standard-IA
- C) S3 Glacier Flexible Retrieval
- D) S3 Glacier Deep Archive

**Q11.** A regulation says financial records stored in S3 must not be deleted or overwritten by anyone, including the root user, for 7 years. Which feature meets this requirement?
- A) S3 Versioning
- B) An IAM policy that denies `s3:DeleteObject` for all users
- C) S3 Object Lock in governance mode
- D) S3 Object Lock in compliance mode

**Q12.** A company's log files are read often for the first 30 days and occasionally for the next 60 days. After that, they must be kept for 7 years but are almost never read. Every file follows the same pattern. What is the MOST cost-effective approach?
- A) Keep all files in S3 Standard
- B) Store all files in S3 Intelligent-Tiering
- C) Use S3 Lifecycle rules to move files from S3 Standard to S3 Standard-IA, then to S3 Glacier Deep Archive
- D) Store all files in S3 Glacier Deep Archive from day one

**Q13.** A company backs up its on-premises servers to physical tapes with its existing backup software. It wants to stop handling physical tapes and keep the backups in AWS, without changing its backup software or process. Which service should it use?
- A) AWS Storage Gateway (Tape Gateway)
- B) AWS Backup
- C) Amazon EFS
- D) AWS Snowball Edge

**Q14.** Users all over the world upload large video files to a single S3 bucket in us-east-1. Uploads from distant countries are slow. What improves upload speed with the LEAST effort?
- A) Set up S3 Cross-Region Replication to other Regions
- B) Turn on S3 Transfer Acceleration for the bucket
- C) Set up AWS Direct Connect for each user's location
- D) Move the objects to S3 Intelligent-Tiering

**Q15.** A company needs shared file storage for its Windows servers. The storage must use the SMB protocol and work with Microsoft Active Directory. Which service should it use?
- A) Amazon EFS
- B) Amazon EBS
- C) Amazon S3
- D) Amazon FSx for Windows File Server

---

<details>
<summary><b>Answers + why each wrong option is wrong (only after you finish!)</b></summary>

**Q1 → C**
- ✅ C: Commit only for the steady baseline (up to ~72% off), and pay On-Demand for the unpredictable peaks, which can't be interrupted.
- ✗ A: You'd pay for 20 reserved instances that sit unused most of the month.
- ✗ B: It works, but you'd miss the big discount on the 10 instances that never stop.
- ✗ D: AWS can take Spot Instances back with 2 minutes' notice, and none of this work can be interrupted.

**Q2 → B**
- ✅ B: Convertible RIs can be exchanged for different instance families, operating systems and tenancy during the term. The discount is smaller than Standard RIs in return.
- ✗ A: Standard RIs give the biggest discount, but you can't change the instance family or OS.
- ✗ C: The trap. An EC2 Instance Savings Plan locks you to one instance family in one Region (you can change size and OS, but only within that family).
- ✗ D: Spot isn't a commitment discount, and instances can be interrupted.
- 💡 A **Compute Savings Plan** would also work (it's even more flexible: any family, size, OS or Region, plus Fargate and Lambda), but it isn't one of the options here.

**Q3 → D**
- ✅ D: Spot is up to 90% off, but AWS can reclaim the instances with 2 minutes' notice. A job that saves its progress and picks up again is a perfect fit.
- ✗ A, B: An interruption would take down the database or the website.
- ✗ C: The trap. "Batch job" sounds like Spot, but a hard deadline plus no restarts means interruptions aren't acceptable.

**Q4 → A**
- ✅ A: A Dedicated Host is a whole physical server for you, with visibility into its sockets and cores. That's what server-bound licenses (BYOL) need.
- ✗ B: The trap. Dedicated Instances also run on hardware no other customer uses, but you get no visibility or control over the physical server's sockets and cores.
- ✗ C: A billing discount, not a kind of hardware.
- ✗ D: Spot is about price and interruptions; it says nothing about the physical server.

**Q5 → C**
- ✅ C: Fargate runs containers with no servers to manage, and it has no 15-minute limit.
- ✗ A: The trap. Lambda is serverless, but one run can last at most 15 minutes.
- ✗ B: You'd be managing EC2 instances.
- ✗ D: Lightsail gives you a simple virtual server, which you still manage.

**Q6 → B**
- ✅ B: Beanstalk (PaaS): upload the code and AWS builds and runs the environment, while you keep access to the EC2 instances and other resources.
- ✗ A: Lambda has no instances to access, and the app would need to be rebuilt as functions.
- ✗ C: Lightsail is a simple server at a fixed monthly price; it doesn't scale the app automatically.
- ✗ D: CloudFormation can create all of this, but only from a template you write yourself; it doesn't run the app for you.

**Q7 → D**
- ✅ D: The Network Load Balancer works at layer 4 (TCP/UDP) and handles millions of requests per second with very low latency.
- ✗ A: The Application Load Balancer handles HTTP/HTTPS (layer 7), not UDP.
- ✗ B: The Gateway Load Balancer is for deploying third-party virtual appliances, such as firewalls.
- ✗ C: The Classic Load Balancer is the old (legacy) generation, and it doesn't support UDP.

**Q8 → A, C**
- ✅ A: Load balancers send traffic only to healthy instances.
- ✅ C: Auto Scaling terminates the unhealthy instance and launches a replacement, to keep the number of instances you asked for.
- ✗ B: No support case is opened automatically.
- ✗ D: The healthy instances keep running.
- ✗ E: Nothing is copied anywhere automatically.

**Q9 → B**
- ✅ B: Snapshots are stored in S3 at the Region level, so you can create a new volume from one in any AZ of that Region.
- ✗ A: The trap. An EBS volume can only be attached to instances in its own AZ.
- ✗ C: EBS volumes have no "Multi-AZ" setting.
- ✗ D: Instance store is temporary storage on the host server; it can't be moved anywhere.

**Q10 → A**
- ✅ A: Built for long-lived data read about once a quarter, with millisecond access. Storage costs less than Standard-IA.
- ✗ B: The trap. Also instant, but storage costs more. It suits data read about once a month.
- ✗ C: Retrieval takes minutes to hours.
- ✗ D: Retrieval takes 12–48 hours.

**Q11 → D**
- ✅ D: Compliance mode makes objects WORM (write once, read many). Nobody, not even the root user, can delete or overwrite them, or shorten the retention period, until it ends.
- ✗ A: Versioning keeps old versions, but someone with permission can still delete them.
- ✗ B: An administrator or the root user could simply change or remove the policy.
- ✗ C: The trap. In governance mode, users with special permissions can override the lock.

**Q12 → C**
- ✅ C: When you know the pattern in advance, lifecycle rules move data to cheaper classes on a schedule, with no monitoring fee.
- ✗ A: You'd pay the highest storage price for 7 years.
- ✗ B: The trap. Intelligent-Tiering is for unknown or changing patterns, and it charges a small monitoring fee for each object. With a known pattern, lifecycle rules cost less.
- ✗ D: Files that are read often in the first month would take 12–48 hours to retrieve, and you'd pay retrieval fees.

**Q13 → A**
- ✅ A: Tape Gateway looks like a tape library to your existing backup software, and stores the virtual tapes in S3 and the Glacier storage classes.
- ✗ B: The trap. AWS Backup manages backups of AWS services centrally; it doesn't act as a tape library for existing backup software.
- ✗ C: EFS is a shared file system for Linux instances.
- ✗ D: Snowball Edge is for one-off bulk transfers, not ongoing backups.

**Q14 → B**
- ✅ B: Transfer Acceleration sends uploads to the nearest edge location, then over AWS's fast global network to the bucket. It's one setting on the bucket.
- ✗ A: Replication copies objects *after* they arrive, so the upload to us-east-1 is still slow.
- ✗ C: Direct Connect is a private line from your own data center; it's impossible for users all over the world.
- ✗ D: Storage classes change the cost, not the upload speed.

**Q15 → D**
- ✅ D: FSx for Windows File Server is a fully managed Windows file system with SMB and Active Directory support.
- ✗ A: The trap. EFS is also shared file storage, but it uses NFS and is built for Linux.
- ✗ B: EBS is block storage, normally attached to one instance.
- ✗ C: S3 is object storage reached over HTTPS, not an SMB file share.

</details>
