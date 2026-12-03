# Day 3: Compute & Storage (part of the 34% Technology domain)

**Time:** about 3 hours, including the tests · **Goal:** know how to run things on AWS (compute), how to pay for them (pricing models), and where to keep data (storage).

> **First:** ⚡ [Warm-up on Day 2](tests/warmup-day3.md) (8 questions, 10 min).
>
> **Priority today:** 🔴 EC2, **EC2 pricing models** (heavily tested), Lambda, Auto Scaling, Load Balancing, Elastic Beanstalk, S3 and its storage classes, EBS vs EFS. 🟡 Containers (ECS/EKS/Fargate), Lightsail, Snow Family, Storage Gateway.
>
> **Lab today:** [Lab 3](hands-on-labs.md#lab-3-day-3-s3-bucket--look-at-ec2-launch-options-20-min): S3 bucket + look at the EC2 launch screen (20 min).
>
> Databases and networking moved to Day 4, so today is lighter. Take your time to understand, not just memorize.
>
> **End of module:** 🔥 [Day 3 hard test](tests/day3-hard-test.md) (15 questions, 25 min).

---

## 3.1 Amazon EC2: renting servers 🔴

**EC2 (Elastic Compute Cloud)** = virtual servers ("instances") you rent by the second.
> 🏠 *Analogy:* renting an **empty apartment**. AWS owns the building. **You** install and patch the OS, software and security settings.

That's why EC2 is **IaaS**: the most control, and the most responsibility for you.

**Instance families**: just recognize the letters:
| Family | Good at | Example |
|---|---|---|
| General purpose (**t**, **m**) | Balanced | Web servers |
| Compute optimized (**c**) | CPU power | Gaming servers, video encoding |
| Memory optimized (**r**, **x**) | Lots of RAM | In-memory databases |
| Storage optimized (**i**, **d**) | Fast disk | Data warehousing |
| Accelerated (**p**, **g**, **inf**, **trn**) | GPUs/ML chips | Machine learning |

---

## 3.2 EC2 pricing models 🔴🔴 (expect 2–4 questions)

> ✈️ **Airline analogy:**
> - **On-Demand** = buy a full-price ticket at the airport. Flexible, most expensive per hour.
> - **Reserved / Savings Plans** = an annual travel pass. Commit for 1–3 years and get a big discount.
> - **Spot** = a standby ticket. Huge discount, but you can be bumped off with 2 minutes' notice.
> - **Dedicated Host** = charter your own private plane.

| Model | Discount | Pick it when… | Trigger words |
|---|---|---|---|
| **On-Demand** | None | Short-term, unpredictable, **must not be interrupted**, testing something new | "unpredictable", "short-term", "no commitment" |
| **Reserved Instances** | Up to ~72% | **Steady, predictable** use for **1 or 3 years** (specific instance type) | "steady state", "predictable", "1 or 3 years" |
| **Savings Plans** | Up to ~72% | Commit to spend **$X per hour** for 1 or 3 years; **flexible** across instance family/size/Region. *Compute Savings Plans also cover Fargate and Lambda* | "flexibility", "commit to spend" |
| **Spot Instances** | Up to **90%** | Work that **can be interrupted** and restarted: batch jobs, data analysis, testing | "can tolerate interruption", "flexible start/end time", "lowest cost" |
| **Dedicated Hosts** | Most expensive | **Bring your own server-bound licenses** (per-socket/per-core) or strict compliance | "existing licenses", "BYOL", "physical server" |
| **Dedicated Instances** | — | Hardware not shared with other AWS customers | "single-tenant" |
| **Capacity Reservations** | — | Guarantee capacity in an AZ | "guarantee capacity" |

**RI payment options:** All Upfront (biggest discount) > Partial Upfront > No Upfront.

### Which commitment discount? 🟡
| Option | Discount | Flexibility |
|---|---|---|
| **Standard Reserved Instances** | Biggest (up to ~72%) | Locked to an instance family and OS. Unused ones can be sold on the **RI Marketplace** |
| **Convertible Reserved Instances** | Smaller (up to ~66%) | Can be **exchanged** for other instance families, operating systems and tenancy |
| **EC2 Instance Savings Plans** | Up to ~72% | One instance **family** in one **Region**; any size, OS or tenancy within it |
| **Compute Savings Plans** | Up to ~66% | **Anything**: any family, size, OS or Region, **plus Fargate and Lambda** |

- **Dedicated Host** = a whole physical server for you, **with visibility of its sockets and cores** (for per-socket/per-core licenses). **Dedicated Instance** = your instances run on hardware no other customer uses, but you get **no** visibility or control of the physical server.
- 💡 **Right-size first, then commit.** AWS Compute Optimizer points out over-sized instances. Buy RIs or Savings Plans only for the steady usage that's left.

> ⚠️ **Trap:** "lowest cost" alone doesn't mean Spot. If the question says the job **cannot be interrupted**, Spot is wrong.

---

## 3.3 Scaling & load balancing 🔴

| Service | What it does | Analogy |
|---|---|---|
| **EC2 Auto Scaling** | Adds instances when busy, removes them when quiet. This is **elasticity** | Restaurant calling in extra waiters on Friday night |
| **Elastic Load Balancing (ELB)** | Spreads traffic across instances in multiple AZs; sends traffic only to healthy ones | Host at the door seating guests at free tables |

ELB types (🟡): **Application LB** (HTTP/HTTPS, layer 7) · **Network LB** (TCP/UDP, extreme performance, layer 4) · **Gateway LB** (third-party security appliances).

- **Auto Scaling types:** **dynamic** (react to load, e.g., keep CPU at 50%) · **scheduled** (add capacity at set times, e.g., 9 AM on weekdays) · **predictive** (learns daily patterns and scales *ahead* of them).
- **Health checks:** the load balancer stops sending traffic to an unhealthy instance, and Auto Scaling (when set to use those health checks) replaces it.
- The **Classic Load Balancer** is the old (legacy) generation. It's rarely the right answer.

---

## 3.4 Less server management: serverless & managed compute

| Service | Tag | What it is | Analogy |
|---|---|---|---|
| **AWS Lambda** | 🔴 | Run code **without servers**. Runs in response to events; pay per request and duration; max **15 minutes** per run | A **taxi**: you just say where to go |
| **AWS Elastic Beanstalk** | 🔴 | **PaaS**: upload your code and AWS sets up servers, load balancer and scaling. You can still see and control the resources | A **furnished apartment** |
| **Amazon Lightsail** | 🟡 | Simple virtual server + fixed monthly price, for beginners and simple sites | A **package holiday**: one price, everything included |
| **Amazon ECS** | 🟡 | AWS's container orchestrator | |
| **Amazon EKS** | 🟡 | Managed **Kubernetes** | Hook: "**K**ubernetes" → E**K**S |
| **AWS Fargate** | 🟡 | **Serverless containers**: run ECS/EKS containers without managing servers | Lambda's cousin for containers |
| **Amazon ECR** | 🟡 | Stores container images | |
| **AWS Batch** | ⚪ | Runs large batch jobs | |
| **AWS Outposts** | 🟡 | AWS servers installed in **your** data center | |

> Hook for "least management" questions: **Lambda / Fargate** (serverless) < **Beanstalk** (PaaS) < **EC2** (you manage most).

---

## 3.5 Storage: three kinds 🔴

| Type | Service | Attached to | Analogy |
|---|---|---|---|
| **Block** | **Amazon EBS** | **One** EC2 instance, in **one AZ** | The hard drive inside your laptop |
| **File** | **Amazon EFS** (Linux) / **FSx** (Windows & others) | **Many** instances at once | The shared office drive |
| **Object** | **Amazon S3** | Accessed over the internet by URL | Coat check: hand in a file, get a ticket (URL) |

- **EBS Snapshots** = backups of EBS volumes (stored in S3)
- **Instance Store** 🟡 = temporary disk physically on the host server. **Data is lost if the instance stops.** Fast, but don't keep anything important there.
- **An EBS volume lives in one AZ.** To move its data to another AZ: take a **snapshot**, then create a new volume from it in the other AZ.
- **EFS** = NFS file system for **Linux**. **FSx for Windows File Server** = **SMB** file shares with **Active Directory**, for Windows. (FSx also comes in Lustre, NetApp ONTAP and OpenZFS versions: ⚪.)

---

## 3.6 Amazon S3 🔴🔴

- Store files ("**objects**", up to 5 TB each) in "**buckets**"
- Bucket names are **globally unique**; the bucket lives in **one Region**
- **Durability: 99.999999999% ("11 nines")**. You'll practically never lose data
- Uses: backups, website images and videos, data lakes, **static website hosting**
- Features: **versioning** (keep old versions), **lifecycle rules** (move old data to cheaper classes automatically), **replication** to another Region, encryption, **Transfer Acceleration** (faster uploads via edge locations)
- **Encryption by default:** since January 2023, every new object is encrypted automatically with **SSE-S3** (S3-managed keys). Choose **SSE-KMS** for more control over the keys.
- **Block Public Access:** one setting, at the bucket or **account** level, that stops any bucket or object from being made public.
- **Object Lock:** **WORM** (write once, read many). **Compliance mode** = nobody, not even the root user, can delete or change objects until the retention period ends. **Governance mode** = users with special permissions can override it.
- **Event notifications:** an upload can trigger a **Lambda** function automatically (e.g., to make a thumbnail).

### S3 storage classes 🔴

> 👕 *Analogy:* clothes you wear **daily** (wardrobe) → **sometimes** (top shelf) → **seasonally** (attic) → **almost never** (paid storage unit across town: cheap, but it takes a day to fetch).

| Class | When | Speed to get data |
|---|---|---|
| **S3 Standard** | Frequently accessed | Instant |
| **S3 Intelligent-Tiering** | **Access pattern unknown or changing**. AWS moves data automatically | Instant |
| **S3 Standard-IA** (Infrequent Access) | Rarely accessed, but needs to be instant when it is | Instant (small retrieval fee) |
| **S3 One Zone-IA** | Infrequent **and easy to re-create** (stored in only one AZ, so less resilient) | Instant |
| **S3 Glacier Instant Retrieval** | Archive accessed about once a quarter | Milliseconds |
| **S3 Glacier Flexible Retrieval** | Archive; waiting minutes to hours is fine | Minutes–hours |
| **S3 Glacier Deep Archive** | **Cheapest.** Keep for years (compliance), almost never read | **12–48 hours** |

> Trigger words: "unknown/changing pattern" → **Intelligent-Tiering** · "cheapest, years, rarely" → **Deep Archive** · "re-creatable, infrequent" → **One Zone-IA**

> ⚠️ **Two classic traps:**
> - A **known** access pattern ("busy for 30 days, then rarely read") → **lifecycle rules**. An **unknown or changing** pattern → **Intelligent-Tiering** (it charges a small monitoring fee per object).
> - Read about **once a quarter** but needed **instantly** → **Glacier Instant Retrieval**. Its storage is cheaper than Standard-IA, which suits data read about once a month.

---

## 3.7 Moving data and hybrid storage 🟡

| Service | Use |
|---|---|
| **AWS Snowball Edge** (Snow Family) | **Physical devices** shipped to you to move **large data offline** when the internet is too slow; can also compute at remote sites. ⚠️ Closed to new customers since November 2025 (Snowcone was discontinued in 2024), but it's still the exam answer for "huge data + slow network" |
| **AWS DataSync** | **Online** transfer of data to AWS storage |
| **AWS Storage Gateway** | **Hybrid**: lets on-prem apps use AWS storage as if it were local. **S3 File Gateway** = an NFS/SMB file share stored in S3, with a local cache · **Volume Gateway** = block storage backed up to AWS · **Tape Gateway** = a virtual tape library for existing backup software |
| **AWS Backup** | Central backup for many AWS services |
| **AWS Transfer Family** | Managed **SFTP / FTPS / FTP** endpoints that save files straight into S3 or EFS (e.g., partners send files by SFTP) |

---

## 🧠 Memory hooks
- EC2 = empty apartment (you patch the OS).
- **On-Demand** = unpredictable/short · **RI/Savings Plans** = steady 1–3 years · **Spot** = interruptible, 90% off · **Dedicated Host** = licenses.
- Auto Scaling = more/fewer servers. Load Balancer = spread traffic.
- Lambda = taxi (serverless, 15 min). Beanstalk = furnished apartment (PaaS). Fargate = serverless containers. EKS = Kubernetes.
- EBS = laptop drive (1 instance, 1 AZ). EFS = shared drive. S3 = coat check, 11 nines.
- Intelligent-Tiering = unknown pattern. Deep Archive = cheapest, 12–48h.
- Snow = offline truckload. Storage Gateway = hybrid.
- Known pattern → **lifecycle rules**; unknown → **Intelligent-Tiering**. Quarterly + instant → **Glacier Instant Retrieval**. "Nobody can delete it for 7 years" → **Object Lock (compliance mode)**.
- Convertible RI / Compute Savings Plan = flexibility. Dedicated **Host** = see the sockets and cores (licenses).

---

## ✅ Recall quiz

1. A batch job can be stopped and restarted at any time. Most cost-effective EC2 option? A) On-Demand B) Dedicated Host C) Spot D) Reserved
2. A web app will run 24/7 for 3 years. Most cost-effective? A) Dedicated Instances B) On-Demand C) Reserved Instances / Savings Plans D) Spot
3. A company has server-bound software licenses. Which option? A) Spot B) On-Demand C) Dedicated Hosts D) Lambda
4. Which service runs code without provisioning servers? A) Lambda B) EBS C) Lightsail D) EC2
5. Which storage is shared by many Linux EC2 instances as a file system? A) S3 Glacier B) EBS C) EFS D) Instance Store
6. Data with unpredictable access patterns, minimizing cost automatically? A) Glacier Deep Archive B) S3 One Zone-IA C) S3 Standard D) S3 Intelligent-Tiering
7. Cheapest storage for data kept 10 years, rarely accessed? A) S3 Standard-IA B) EFS C) EBS D) Glacier Deep Archive
8. Which service runs containers without managing servers? A) Outposts B) EC2 C) Lightsail D) Fargate
9. A developer wants to upload code and have AWS handle capacity, load balancing and scaling. Which service? A) EC2 B) Elastic Beanstalk C) CloudFormation D) Lambda
10. Which feature automatically adds EC2 instances when demand rises? A) EC2 Auto Scaling B) ELB C) CloudFront D) Route 53

<details>
<summary><b>Answers</b></summary>

1 C · 2 C · 3 C · 4 A · 5 C · 6 D · 7 D · 8 D · 9 B · 10 A. **Target: 8+/10**
</details>

---

## 🎯 Scenario round (exam-style)

**S1.** A company runs nightly data-processing jobs. They must finish by morning but can be paused and resumed. The company wants the LOWEST cost. Which option?
A) Dedicated Hosts B) On-Demand Instances C) Reserved Instances D) Spot Instances

**S2.** A company's payroll app runs on a fixed number of EC2 instances 24/7. It expects to change instance types next year as it modernizes, and may also use Lambda. Which pricing option gives the biggest discount with that flexibility?
A) On-Demand Instances B) Standard Reserved Instances C) Compute Savings Plans D) Spot Instances

**S3.** A company stores log files that are accessed often in the first 30 days and almost never after 90 days. They must be kept for 7 years. What is the MOST cost-effective approach?
A) Keep everything in S3 Standard B) Use S3 lifecycle rules to move files to cheaper classes, ending in Glacier Deep Archive C) Store them on EBS volumes D) Use S3 One Zone-IA for all of them

**S4.** A team wants to run a small piece of code every time a file is uploaded to S3. It runs for about 10 seconds. They don't want to manage any servers. Which service?
A) AWS Lambda B) AWS Elastic Beanstalk C) Amazon EC2 D) Amazon Lightsail

**S5.** An EC2 instance stores important data on an **instance store** volume. What happens to that data if the instance is stopped?
A) It is lost B) It stays on the instance store C) It is saved automatically to S3 D) It moves to EBS

<details>
<summary><b>Answers + why the others are wrong</b></summary>

**S1: D.** Interruptible + lowest cost = Spot.
- B ✗ works, but costs much more.
- C ✗ needs a 1–3 year steady commitment; nightly jobs don't justify that.
- A ✗ is the most expensive option and is for licensing.

**S2: C.** Compute Savings Plans apply across instance families and Regions *and* to Lambda/Fargate.
- B ✗ Standard RIs lock you into an instance type, so less flexible.
- D ✗ Payroll can't be interrupted.
- A ✗ gives no discount.

**S3: B.** Lifecycle rules automatically move data down the tiers as it gets older.
- A ✗ is expensive for 7 years of rarely-read data.
- C ✗ EBS is block storage for a running instance, not long-term archive, and it's pricey.
- D ✗ One Zone-IA isn't the cheapest for long-term archive, and it's less resilient for 7-year compliance data.

**S4: A.** Event-driven, short-running, no servers = Lambda.
- C ✗ means managing servers. B ✗ Beanstalk still runs EC2 servers behind the scenes. D ✗ Lightsail is a server.

**S5: A.** Instance store is temporary (ephemeral), so the data is lost on stop or terminate.
- C, D ✗ Nothing is copied automatically. B ✗ That's how **EBS** behaves, not instance store.
</details>

---

## 🔥 End of module: hard test

Take the **[Day 3 hard test](tests/day3-hard-test.md)** now: 15 questions, 25 minutes, no notes. It's harder than the real exam on purpose, so don't worry if it stretches you. Log every miss in [my-mistakes.md](my-mistakes.md).

⚡ **Tomorrow:** before opening Day 4, take the **[warm-up on today's material](tests/warmup-day4.md)** (8 questions, 10 minutes).
