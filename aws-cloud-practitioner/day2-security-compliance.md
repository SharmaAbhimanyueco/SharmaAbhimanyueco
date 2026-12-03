# Day 2: Security & Compliance (30% of exam, the biggest single domain after Technology)

**Time:** 2.5–3 hours · **Goal:** master the Shared Responsibility Model, IAM, and "which security service does what".

---

## 2.1 Shared Responsibility Model ⭐⭐⭐ (guaranteed questions)

> **AWS = security OF the cloud.** **Customer = security IN the cloud.**

| AWS is responsible for | Customer is responsible for |
|---|---|
| Physical security of data centers | **Customer data** |
| Hardware, global network | **IAM**: users, permissions, MFA |
| Hypervisor / virtualization layer | **Guest OS** patching on EC2 |
| Managed service infrastructure (e.g., patching RDS DB engine, Lambda runtime) | **Security group / firewall** configuration |
| Decommissioning old storage devices | **Encryption** choices (client-side, server-side) |
| | Application code |

### It shifts depending on the service
| Service | Who patches the OS? |
|---|---|
| **EC2** (IaaS) | **Customer** |
| **RDS** (managed) | **AWS** patches DB engine and OS. Customer manages DB users, security groups and backups settings |
| **Lambda / S3 / DynamoDB** (abstracted) | **AWS**. Customer handles data, access and code |

**Shared controls** (both parties): Patch management, Configuration management, Awareness and training. (AWS does its part for infrastructure; you do yours for your systems.)

> 🏠 **Analogy:** AWS builds and guards the apartment building. You lock your own door and decide who gets a key.

---

## 2.2 IAM: Identity and Access Management ⭐⭐

IAM is **global** (not Region-specific) and **free**.

| Concept | Meaning |
|---|---|
| **Root user** | The email you signed up with. Has full access. **Lock it away**: enable MFA, don't use it daily, don't create access keys for it |
| **IAM User** | A person or app with long-term credentials |
| **IAM Group** | A collection of users. Attach policies to groups, not individuals |
| **IAM Role** | **Temporary** credentials assumed by a service (e.g., EC2 accessing S3) or by federated users |
| **IAM Policy** | JSON document that allows or denies permissions |
| **MFA** | Multi-factor authentication. Always enable for root and privileged users |

### Things only the root user can do (memorize a few)
- Change account settings (name, email, root password)
- Close the AWS account
- Change or cancel the AWS Support plan
- Restore IAM user permissions if locked out
- Register as a seller in Reserved Instance Marketplace

### Best practices
- **Principle of least privilege**: grant only what's needed
- Use **roles** for applications on EC2 (never hard-code access keys)
- Rotate credentials; use **IAM Access Analyzer** and the **credential report**

### Related identity services
| Service | Use it for |
|---|---|
| **IAM Identity Center** (formerly AWS SSO) | Single sign-on across **multiple AWS accounts** and apps |
| **Amazon Cognito** | Sign-up and sign-in for **your app's customers** (mobile/web users) |
| **AWS Directory Service** | Managed Microsoft Active Directory |
| **AWS Organizations** | Manage **multiple accounts** centrally, **consolidated billing**, **Service Control Policies (SCPs)** to restrict what accounts can do |
| **AWS Control Tower** | Set up a secure multi-account environment ("landing zone") quickly, using best practices |

---

## 2.3 Security services: "which one does what?" ⭐⭐⭐

This table is gold. Most security questions are "which service…?"

| Service | One-liner | Trigger words |
|---|---|---|
| **AWS Shield** | DDoS protection. **Standard** = free and automatic. **Advanced** = paid, 24/7 DDoS response team, cost protection | "DDoS" |
| **AWS WAF** | Web Application Firewall: blocks **SQL injection, cross-site scripting (XSS)**, filters by IP/country | "SQL injection", "layer 7", "web exploits" |
| **Amazon GuardDuty** | **Threat detection** using ML on logs (CloudTrail, VPC Flow Logs, DNS) | "malicious activity", "intelligent threat detection" |
| **Amazon Inspector** | **Vulnerability scanning** of EC2, containers and Lambda (CVEs, network exposure) | "software vulnerabilities", "assess EC2" |
| **Amazon Macie** | Finds **sensitive data (PII)** in **S3** using ML | "PII", "sensitive data in S3" |
| **Amazon Detective** | **Investigates** root cause of security findings | "investigate", "root cause" |
| **AWS Security Hub** | **Central dashboard** of security findings and best-practice checks | "single view", "aggregate findings" |
| **AWS KMS** | Create and manage **encryption keys** | "encryption keys", "manage keys" |
| **AWS CloudHSM** | **Dedicated hardware** security module, which you fully control | "dedicated hardware", "FIPS 140-2 Level 3" |
| **AWS Secrets Manager** | Store and **automatically rotate** secrets (DB passwords, API keys) | "rotate credentials" |
| **AWS Certificate Manager (ACM)** | Free **SSL/TLS certificates** | "HTTPS", "certificates" |
| **AWS Firewall Manager** | Manage WAF/Shield/security group rules across **many accounts** | "centrally manage firewall rules" |
| **AWS Artifact** | Download **compliance reports** (SOC, PCI, ISO) and agreements | "compliance reports", "audit documents" |
| **AWS Audit Manager** | Continuously audit your usage for compliance | "audit evidence collection" |
| **AWS Config** | **Records configuration history** and checks resources against rules | "configuration changes", "compliance of resources over time" |
| **AWS CloudTrail** | **Logs every API call**: who did what, when | "who deleted", "audit API calls" |
| **Amazon CloudWatch** | **Monitoring**: metrics, logs, alarms | "CPU utilization", "alarm" |
| **AWS Trusted Advisor** | Recommendations on **cost, performance, security, fault tolerance, service limits, operational excellence** | "best practice checks", "recommendations" |

> 🔑 **Classic confusion pairs:**
> - **CloudTrail = WHO did it** (API audit). **CloudWatch = HOW it's performing** (metrics). **Config = WHAT changed** (resource config history).
> - **GuardDuty = detect threats.** **Inspector = scan for vulnerabilities.** **Macie = find PII in S3.**
> - **Shield = DDoS.** **WAF = web attacks (SQLi/XSS).**
> - **KMS = AWS-managed shared hardware.** **CloudHSM = your own dedicated hardware.**

---

## 2.4 Network security (preview of Day 3)

| | **Security Group** | **Network ACL (NACL)** |
|---|---|---|
| Level | **Instance** level | **Subnet** level |
| State | **Stateful** (return traffic is allowed automatically) | **Stateless** (must allow both directions) |
| Rules | **Allow only** | Allow **and Deny** |

> Hook: Security **G**roup = **G**uard at your door. NACL = guard at the neighborhood gate.

---

## 2.5 Encryption & compliance

- **Encryption at rest**: data stored (S3, EBS, RDS); uses **KMS**
- **Encryption in transit**: data moving; uses **TLS/SSL** (ACM certificates)
- **AWS Artifact** = where you get compliance reports
- **AWS Compliance Programs**: AWS is certified for SOC 1/2/3, PCI DSS, ISO 27001, HIPAA-eligible, etc. **But your app is not automatically compliant.** That part is your responsibility.
- **AWS Acceptable Use Policy**: what you're not allowed to do on AWS. Penetration testing on many services is allowed **without prior approval**.
- **AWS Abuse team**: report AWS resources being used for abuse (spam, attacks)

---

## 🧠 Memory hooks
- **OF the cloud = AWS. IN the cloud = you.** EC2 OS patching = **you**.
- Root user: MFA on, don't use daily. Roles = temporary credentials.
- Organizations + **SCPs** = control many accounts. Identity Center = SSO.
- Shield (DDoS), WAF (SQLi/XSS), GuardDuty (threats), Inspector (vulnerabilities), Macie (PII in S3)
- CloudTrail (who), CloudWatch (metrics), Config (what changed)
- Artifact = compliance reports

---

## ✅ Self-check quiz

1. Under the Shared Responsibility Model, who patches the guest OS on an EC2 instance?
   A) AWS B) The customer C) Both D) The OS vendor
2. Who is responsible for the physical security of AWS data centers?
   A) Customer B) AWS C) Shared D) Third-party auditors
3. A company wants to see which IAM user deleted an S3 bucket. Which service?
   A) CloudWatch B) AWS Config C) CloudTrail D) GuardDuty
4. Which service protects web apps from SQL injection?
   A) Shield B) AWS WAF C) Inspector D) Macie
5. Where can a customer download AWS's SOC 2 and PCI compliance reports?
   A) AWS Artifact B) Trusted Advisor C) Security Hub D) AWS Config
6. Best practice for an application on EC2 that needs to access S3?
   A) Store access keys in the code B) Use the root user C) Attach an IAM role to the instance D) Make the bucket public
7. Which service uses ML to identify PII stored in S3?
   A) GuardDuty B) Macie C) Detective D) Inspector
8. Which task can ONLY the root user perform?
   A) Create an IAM user B) Change the AWS Support plan C) Launch EC2 D) Create an S3 bucket
9. A company needs a dedicated, single-tenant hardware device to store encryption keys. Which service?
   A) KMS B) Secrets Manager C) CloudHSM D) ACM
10. Which statement about Security Groups is correct?
    A) Stateless, subnet-level B) Stateful, instance-level C) Support deny rules D) Apply to the whole Region
11. Which service gives a company the ability to restrict which services member accounts can use?
    A) IAM policies B) AWS Organizations SCPs C) AWS Config D) Control Tower only
12. Which service continuously monitors for malicious activity using CloudTrail, VPC Flow Logs and DNS logs?
    A) Inspector B) GuardDuty C) Security Hub D) Shield
13. Which TWO are customer responsibilities when using Amazon RDS? (Choose TWO)
    A) Patching the DB engine B) Managing database user permissions C) Physical server maintenance D) Configuring security groups E) Replacing failed disks
14. Which service automatically rotates database credentials?
    A) KMS B) Secrets Manager C) IAM D) Systems Manager Parameter Store

<details>
<summary><b>Answers</b></summary>

1. **B**
2. **B**
3. **C**: CloudTrail logs API calls (who)
4. **B**
5. **A**
6. **C**
7. **B**
8. **B**
9. **C**
10. **B**
11. **B**
12. **B**
13. **B, D**: AWS patches the engine and handles hardware
14. **B**

**Target: 12+/14.** Security is 30% of the exam. If you scored lower, redo section 2.3 tonight.
</details>
