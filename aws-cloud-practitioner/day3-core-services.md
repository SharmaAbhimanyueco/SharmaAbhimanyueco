# Day 3: Core Services: Compute, Storage, Databases, Networking (part of the 34% Technology domain)

**Time:** 3 hours · **Goal:** for each service, know **what it is**, **when to pick it**, and **how it differs** from look-alikes.

---

## 3.1 Compute ⭐⭐

### Amazon EC2 (Elastic Compute Cloud)
Virtual servers. **You manage the OS** (IaaS).

**Instance families** (just recognize them):
| Family | Optimized for | Example use |
|---|---|---|
| General purpose (t, m) | Balanced | Web servers |
| Compute optimized (c) | CPU | Gaming servers, batch, HPC |
| Memory optimized (r, x) | RAM | In-memory databases |
| Storage optimized (i, d) | Disk I/O | Data warehouses |
| Accelerated (p, g, inf, trn) | GPU/ML chips | Machine learning |

### EC2 pricing models ⭐⭐⭐ (very commonly tested)
| Model | Discount | Best for | Trigger words |
|---|---|---|---|
| **On-Demand** | None | Short-term, unpredictable, **can't be interrupted**, testing | "unpredictable", "short-term", "no commitment" |
| **Reserved Instances (RI)** | Up to ~72% | **Steady-state** usage, 1- or 3-year commitment | "steady", "predictable", "1 or 3 years" |
| **Savings Plans** | Up to ~72% | Commit to **$/hour** spend for 1 or 3 years. Flexible across instance family and Region (Compute SP also covers Fargate and Lambda) | "flexible commitment", "$ per hour" |
| **Spot Instances** | Up to **90%** | Workloads that **can be interrupted** (batch, data analysis, CI) | "interruptible", "flexible start/end", "cheapest" |
| **Dedicated Hosts** | Most expensive | **Server-bound software licenses**, compliance needing a physical server | "existing licenses (BYOL)", "per-socket licensing" |
| **Dedicated Instances** | | Hardware not shared with other customers | "single-tenant hardware" |
| **Capacity Reservations** | None | Reserve capacity in an AZ | "guarantee capacity" |

> Payment options for RIs: **All Upfront** (biggest discount) > **Partial Upfront** > **No Upfront**.

### Scaling and load balancing
- **EC2 Auto Scaling**: adds or removes instances automatically (elasticity)
- **Elastic Load Balancing (ELB)**: distributes traffic across instances in multiple AZs
  - **Application LB** (HTTP/HTTPS, layer 7), **Network LB** (TCP/UDP, ultra-high performance, layer 4), **Gateway LB** (third-party appliances)

### Serverless and containers
| Service | What it is |
|---|---|
| **AWS Lambda** | Run code **without servers**. Pay per request and duration. Max **15 minutes** per run. Event-driven |
| **Amazon ECS** | AWS's own container orchestration |
| **Amazon EKS** | Managed **Kubernetes** |
| **AWS Fargate** | **Serverless compute for containers** (works with ECS/EKS; no servers to manage) |
| **Amazon ECR** | Container image registry |
| **AWS Elastic Beanstalk** | **PaaS**: upload code, AWS handles provisioning, load balancing and scaling |
| **Amazon Lightsail** | Simple VPS with fixed monthly price, for **beginners** and simple websites |
| **AWS Batch** | Run batch jobs at any scale |
| **AWS App Runner** | Deploy web apps/containers with zero infra knowledge |

---

## 3.2 Storage ⭐⭐

### The three types
| Type | AWS service | Think of it as |
|---|---|---|
| **Block** | **Amazon EBS** | A hard drive attached to **one** EC2 instance (in **one AZ**) |
| **File** | **Amazon EFS** (Linux), **FSx** (Windows, Lustre, NetApp, OpenZFS) | A shared network drive for **many** instances |
| **Object** | **Amazon S3** | Unlimited storage for files via URL. Objects up to 5 TB |

- **EC2 Instance Store**: temporary block storage physically on the host. **Data is lost when the instance stops.**
- **EBS Snapshots**: backups of EBS volumes, stored in S3

### Amazon S3 ⭐⭐⭐
- Buckets (globally unique names) hold objects. Bucket lives in **one Region**.
- **Durability 99.999999999% (11 nines)**
- Features: versioning, lifecycle policies, static website hosting, replication (CRR/SRR), encryption, **S3 Transfer Acceleration** (fast uploads via edge locations)

**S3 storage classes** (from hot to cold):
| Class | Use | Retrieval |
|---|---|---|
| **S3 Standard** | Frequently accessed | Instant |
| **S3 Intelligent-Tiering** | **Unknown or changing** access patterns. Auto-moves data | Instant |
| **S3 Standard-IA** | Infrequent access, but needs to be fast | Instant (retrieval fee) |
| **S3 One Zone-IA** | Infrequent, **re-creatable** data, stored in 1 AZ | Instant |
| **S3 Glacier Instant Retrieval** | Archive accessed ~quarterly | Milliseconds |
| **S3 Glacier Flexible Retrieval** | Archive | Minutes to hours |
| **S3 Glacier Deep Archive** | **Cheapest**. Long-term (7–10 yrs, compliance) | **Up to 12–48 hours** |

> Hook: "unknown access pattern" → **Intelligent-Tiering**. "Cheapest, rarely accessed, retrieval in hours is OK" → **Deep Archive**.

### Other storage
- **AWS Storage Gateway**: **hybrid**. Connects on-prem apps to AWS storage
- **AWS Backup**: centralized backup across AWS services
- **AWS Elastic Disaster Recovery**: replicate servers for fast recovery

---

## 3.3 Databases ⭐⭐

| Service | Type | Pick it when |
|---|---|---|
| **Amazon RDS** | Relational (SQL), managed. MySQL, PostgreSQL, MariaDB, Oracle, SQL Server | Traditional SQL apps, without managing servers |
| **Amazon Aurora** | Relational, AWS-built, MySQL/PostgreSQL compatible | **5x faster than MySQL**, high performance, high availability |
| **Amazon DynamoDB** | **NoSQL** key-value, **serverless** | **Single-digit millisecond** latency at any scale |
| **Amazon ElastiCache** | In-memory cache (Redis/Valkey/Memcached) | Speed up reads, session storage |
| **Amazon MemoryDB** | Durable in-memory DB (Redis-compatible) | |
| **Amazon Redshift** | **Data warehouse** | Analytics, OLAP, BI on petabytes |
| **Amazon DocumentDB** | Document DB (MongoDB-compatible) | JSON documents |
| **Amazon Neptune** | **Graph** database | Social networks, recommendations, fraud graphs |
| **Amazon Keyspaces** | Cassandra-compatible | |
| **Amazon Timestream** | Time-series | IoT sensor data |
| **Amazon QLDB** | Ledger (immutable). Being retired, but may still appear | Immutable transaction history |

- **RDS Multi-AZ** = **high availability** (standby copy in another AZ, automatic failover)
- **RDS Read Replicas** = **read performance / scaling**
- Running a database **on EC2** = you manage everything. On **RDS** = AWS manages patching and backups.

> Hook: SQL → **RDS/Aurora**. NoSQL fast → **DynamoDB**. Analytics/warehouse → **Redshift**. Relationships/graph → **Neptune**. Caching → **ElastiCache**.

---

## 3.4 Networking ⭐⭐

### Amazon VPC (Virtual Private Cloud)
Your own isolated network in AWS.

| Component | Purpose |
|---|---|
| **Subnet** | Section of a VPC in **one AZ**. **Public** (has a route to the internet) or **private** |
| **Internet Gateway (IGW)** | Lets a VPC talk to the internet |
| **NAT Gateway** | Lets **private** subnet instances reach the internet (outbound only) |
| **Route Table** | Rules for where traffic goes |
| **Security Group** | Instance firewall, **stateful**, allow-only |
| **Network ACL** | Subnet firewall, **stateless**, allow and deny |
| **VPC Peering** | Connect two VPCs privately |
| **AWS Transit Gateway** | **Hub** connecting many VPCs and on-prem networks |
| **VPC Endpoints / PrivateLink** | Access AWS services privately, without the internet |
| **VPC Flow Logs** | Log IP traffic |

### Connecting on-prem to AWS
| Service | What it is |
|---|---|
| **AWS Site-to-Site VPN** | Encrypted tunnel **over the public internet**. Quick, cheap |
| **AWS Direct Connect** | **Dedicated private physical connection**. Consistent performance, doesn't use the internet |
| **AWS Client VPN** | Individual users connect to AWS |

### Edge and DNS
| Service | What it is |
|---|---|
| **Amazon CloudFront** | **CDN**. Caches content at edge locations |
| **Amazon Route 53** | **DNS** service. Domain registration, health checks, routing policies (latency, geolocation, failover, weighted) |
| **AWS Global Accelerator** | Uses AWS's global network to improve performance of apps (static IPs) |
| **Amazon API Gateway** | Create and manage APIs (often in front of Lambda) |

---

## 🧠 Memory hooks
- **Spot = interruptible & cheapest (90%)**. **RI/Savings Plans = steady 1–3 yrs**. **On-Demand = short, unpredictable**. **Dedicated Host = licenses**.
- Lambda = serverless functions (15 min). Fargate = serverless containers. Beanstalk = PaaS. Lightsail = simple.
- EBS = block, 1 AZ. EFS = shared file. S3 = object, 11 nines.
- Intelligent-Tiering = unknown pattern. Deep Archive = cheapest.
- RDS Multi-AZ = HA. Read Replica = performance. DynamoDB = NoSQL. Redshift = warehouse.
- VPN = internet + encrypted. Direct Connect = private dedicated line.
- CloudFront = CDN. Route 53 = DNS.

---

## ✅ Self-check quiz

1. A batch job can be stopped and restarted at any time. Most cost-effective EC2 option?
   A) On-Demand B) Reserved C) Spot D) Dedicated Host
2. A web app will run 24/7 for the next 3 years. Most cost-effective?
   A) On-Demand B) Spot C) Reserved Instances or Savings Plans D) Dedicated Instances
3. A company has server-bound software licenses. Which option?
   A) Spot B) Dedicated Hosts C) On-Demand D) Lambda
4. Which service runs code without provisioning servers?
   A) EC2 B) Lambda C) Lightsail D) EBS
5. Which storage is shared by many EC2 Linux instances as a file system?
   A) EBS B) EFS C) S3 Glacier D) Instance Store
6. Data with unpredictable access patterns, minimizing cost automatically?
   A) S3 Standard B) S3 Intelligent-Tiering C) S3 One Zone-IA D) Glacier Deep Archive
7. Cheapest storage for compliance data kept for 10 years, rarely accessed?
   A) S3 Standard-IA B) S3 Glacier Deep Archive C) EBS D) EFS
8. A NoSQL database with single-digit millisecond latency at any scale?
   A) RDS B) Redshift C) DynamoDB D) Neptune
9. Which RDS feature provides high availability with automatic failover?
   A) Read Replicas B) Multi-AZ deployment C) Snapshots D) ElastiCache
10. A dedicated private connection from on-premises to AWS that does not use the internet?
    A) Site-to-Site VPN B) Direct Connect C) CloudFront D) Internet Gateway
11. Which service is a DNS service?
    A) CloudFront B) Route 53 C) API Gateway D) Global Accelerator
12. Which firewall operates at the subnet level and is stateless?
    A) Security Group B) Network ACL C) AWS WAF D) Shield
13. Which service runs containers without managing servers?
    A) EC2 B) Fargate C) Lightsail D) Outposts
14. Data warehouse for running complex analytical queries on petabytes?
    A) Aurora B) DynamoDB C) Redshift D) ElastiCache
15. A developer wants to upload code and have AWS handle capacity, load balancing and scaling automatically. Which service?
    A) EC2 B) Elastic Beanstalk C) CloudFormation D) Lambda

<details>
<summary><b>Answers</b></summary>

1. **C** 2. **C** 3. **B** 4. **B** 5. **B** 6. **B** 7. **B** 8. **C** 9. **B** 10. **B** 11. **B** 12. **B** 13. **B** 14. **C** 15. **B**

**Target: 13+/15.**
</details>
