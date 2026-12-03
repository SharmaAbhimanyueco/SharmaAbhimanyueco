# Day 2: Security & Compliance (30% of exam)

**Time:** about 3 hours, including the tests · **Goal:** master the Shared Responsibility Model, IAM, and "which security service does what".

> **First:** ⚡ [Warm-up on Day 1](tests/warmup-day2.md) (8 questions, 10 min).
>
> **Priority today:** 🔴 Shared Responsibility (2.1), IAM basics (2.2), and these services from the 2.3 table: **Shield, WAF, GuardDuty, Inspector, Macie, KMS, Secrets Manager, CloudTrail, CloudWatch, Config, Artifact, Trusted Advisor**. Everything else in 2.3 is 🟡 (one line is enough).
>
> **Lab today:** [Lab 2](hands-on-labs.md#lab-2-day-2-secure-the-root-user--create-an-iam-user-20-min): root MFA + IAM user (20 min).
>
> **End of module:** 🔥 [Day 2 hard test](tests/day2-hard-test.md) (15 questions, 25 min).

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

**Three kinds of controls** (AWS's own terms, worth recognizing):
- **Inherited controls**: AWS handles them completely, and you inherit them. Example: **physical and environmental** controls.
- **Shared controls**: AWS does its part for the infrastructure, and you do yours for your systems. Examples: **patch management**, **configuration management**, **awareness and training**.
- **Customer-specific controls**: yours alone. Example: routing and protecting data within your own security zones.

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
- Change account settings: account name, **root email address**, **root password**
- **Close the AWS account**
- Restore IAM user permissions when every administrator is locked out
- Activate IAM access to the Billing and Cost Management console
- Register as a seller in the Reserved Instance Marketplace
- Turn on MFA Delete for an S3 bucket

> ⚠️ Older study guides also list "change or cancel the AWS Support plan". AWS's current list no longer clearly includes it, so if an option says **close the account** or **change the root email or password**, pick that one.

### Best practices
- **Principle of least privilege**: grant only what's needed
- Use **roles** for applications on EC2 (never hard-code access keys), and **cross-account roles** to give another AWS account (e.g., external auditors) temporary access
- Put users in **groups** and attach policies to the groups, not to each user
- Turn on **MFA**. Supported types: **passkeys and FIDO security keys**, **virtual authenticator apps** on a phone, and **hardware TOTP tokens**
- **Leaked access keys?** Deactivate them immediately, then delete and replace them
- **IAM Access Analyzer**: finds resources (S3 buckets, IAM roles, KMS keys…) shared with someone **outside** your account or organization
- **IAM credential report**: a downloadable list of every user and the status of their passwords, access keys and MFA

### How IAM decides: explicit deny wins
1. Everything is **denied by default**.
2. An **allow** in a policy grants access…
3. …but an **explicit deny** anywhere (IAM policy, SCP, resource policy) **always wins** over any allow.
4. **SCPs never grant permissions.** They only set the maximum for every user and role in a member account, including its root user. IAM must still allow the action.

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
| **AWS WAF** | Web Application Firewall: blocks **SQL injection, cross-site scripting (XSS)**, filters by IP/country. **Rate-based rules** limit floods from one IP; **managed rule groups** are ready-made rule sets (e.g., the OWASP Top 10) | "SQL injection", "layer 7", "web exploits", "rate limit" |
| **Amazon GuardDuty** | **Threat detection** using ML on logs (CloudTrail, VPC Flow Logs, DNS) | "malicious activity", "intelligent threat detection" |
| **Amazon Inspector** | **Vulnerability scanning** of EC2, containers and Lambda (CVEs, network exposure) | "software vulnerabilities", "assess EC2" |
| **Amazon Macie** | Finds **sensitive data (PII)** in **S3** using ML; also flags **public or unencrypted buckets** | "PII", "sensitive data in S3" |
| **Amazon Detective** | **Investigates** root cause of security findings | "investigate", "root cause" |
| **AWS Security Hub** | **Central dashboard** of security findings and best-practice checks | "single view", "aggregate findings" |
| **AWS KMS** | Create and manage **encryption keys**, used by S3, EBS, RDS and more. Keys never leave KMS unencrypted, and every use of a key is logged in **CloudTrail** | "encryption keys", "manage keys" |
| **AWS CloudHSM** | **Dedicated, single-tenant** hardware security module that **only you** control | "dedicated HSM", "single-tenant", "exclusive control of keys" |
| **AWS Secrets Manager** | Store and **automatically rotate** secrets (DB passwords, API keys). *Systems Manager Parameter Store* can also store encrypted values, but it has **no built-in rotation** | "rotate credentials" |
| **AWS Certificate Manager (ACM)** | Free public **SSL/TLS certificates**, **renewed automatically** | "HTTPS", "certificates" |
| **AWS Firewall Manager** | Manage WAF/Shield/security group rules across **many accounts** | "centrally manage firewall rules" |
| **AWS Artifact** | Download AWS's **compliance reports** (SOC, PCI, ISO) and accept **agreements** (e.g., the BAA for HIPAA) | "compliance reports", "audit documents", "BAA" |
| **AWS Audit Manager** | Continuously collects evidence about **your own** AWS usage and maps it to frameworks (PCI DSS, GDPR…) | "audit evidence collection" |
| **AWS Config** | **Records configuration history** and checks resources against **rules**; **remediation** can fix non-compliant resources automatically | "configuration changes", "compliance of resources over time" |
| **AWS CloudTrail** | **Logs every API call**: who did what, when. An **organization trail** logs every account in AWS Organizations into one place | "who deleted", "audit API calls" |
| **Amazon CloudWatch** | **Monitoring**: metrics, logs, alarms | "CPU utilization", "alarm" |
| **AWS Trusted Advisor** | Recommendations on **cost, performance, security, fault tolerance, service limits, operational excellence** | "best practice checks", "recommendations" |

> 🔑 **Classic confusion pairs:**
> - **CloudTrail = WHO did it** (API audit). **CloudWatch = HOW it's performing** (metrics). **Config = WHAT changed** (resource config history).
> - **GuardDuty = detect threats.** **Inspector = scan for vulnerabilities.** **Macie = find PII in S3.**
> - **Shield = DDoS.** **WAF = web attacks (SQLi/XSS).**
> - **KMS = AWS-managed shared hardware.** **CloudHSM = your own dedicated hardware.**

---

## 2.4 Network security (more on Day 4)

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
- **AWS Acceptable Use Policy**: what you're not allowed to do on AWS. Penetration testing of many services (e.g., EC2, RDS, Lambda) is allowed **without prior approval**; some activities, such as DDoS simulations, follow separate rules.
- **AWS Trust & Safety team** (older name: AWS Abuse team): report AWS resources being used for abuse (spam, port scanning, DDoS attacks)

---

## 🧠 Memory hooks
- **OF the cloud = AWS. IN the cloud = you.** EC2 OS patching = **you**.
- Root user: MFA on, don't use daily. Roles = temporary credentials.
- Organizations + **SCPs** = control many accounts. Identity Center = SSO.
- Shield (DDoS), WAF (SQLi/XSS), GuardDuty (threats), Inspector (vulnerabilities), Macie (PII in S3)
- CloudTrail (who), CloudWatch (metrics), Config (what changed)
- Artifact = compliance reports
- **Explicit deny always wins.** SCPs only limit, never grant. Inherited = physical; shared = patching, configuration, training.

---

## ✅ Self-check quiz

1. Under the Shared Responsibility Model, who patches the guest OS on an EC2 instance?
   A) AWS B) The OS vendor C) Both D) The customer
2. Who is responsible for the physical security of AWS data centers?
   A) AWS B) Shared C) Customer D) Third-party auditors
3. A company wants to see which IAM user deleted an S3 bucket. Which service?
   A) CloudWatch B) CloudTrail C) GuardDuty D) AWS Config
4. Which service protects web apps from SQL injection?
   A) Shield B) Inspector C) Macie D) AWS WAF
5. Where can a customer download AWS's SOC 2 and PCI compliance reports?
   A) Security Hub B) AWS Config C) Trusted Advisor D) AWS Artifact
6. Best practice for an application on EC2 that needs to access S3?
   A) Attach an IAM role to the instance B) Make the bucket public C) Store access keys in the code D) Use the root user
7. Which service uses ML to identify PII stored in S3?
   A) Inspector B) Macie C) GuardDuty D) Detective
8. Which task can ONLY the root user perform?
   A) Create an S3 bucket B) Close the AWS account C) Create an IAM user D) Launch EC2
9. A company needs a dedicated, single-tenant hardware device to store encryption keys. Which service?
   A) Secrets Manager B) CloudHSM C) KMS D) ACM
10. Which statement about Security Groups is correct?
    A) Stateless, subnet-level B) Support deny rules C) Stateful, instance-level D) Apply to the whole Region
11. Which service gives a company the ability to restrict which services member accounts can use?
    A) AWS Config B) Control Tower only C) IAM policies D) AWS Organizations SCPs
12. Which service continuously monitors for malicious activity using CloudTrail, VPC Flow Logs and DNS logs?
    A) Inspector B) Shield C) GuardDuty D) Security Hub
13. Which TWO are customer responsibilities when using Amazon RDS? (Choose TWO)
    A) Physical server maintenance B) Replacing failed disks C) Patching the DB engine D) Configuring security groups E) Managing database user permissions
14. Which service automatically rotates database credentials?
    A) IAM B) Secrets Manager C) KMS D) Systems Manager Parameter Store

<details>
<summary><b>Answers</b></summary>

1. **D**
2. **A**
3. **B**: CloudTrail logs API calls (who)
4. **D**
5. **D**
6. **A**
7. **B**
8. **B**
9. **B**
10. **C**
11. **D**
12. **C**
13. **D, E**: AWS patches the engine and handles hardware
14. **B**

**Target: 12+/14.** Security is 30% of the exam. If you scored lower, redo section 2.3 tonight.
</details>

---

## 🎯 Scenario round (exam-style)

**S1.** A company uses Amazon RDS for MySQL. Which task is AWS's responsibility?
A) Deciding whether to encrypt the data B) Creating database users and passwords C) Configuring security group rules D) Patching the underlying OS and database engine

**S2.** The security team wants to be alerted if an EC2 instance starts communicating with a known malicious IP address. Which service?
A) AWS WAF B) Amazon GuardDuty C) Amazon Inspector D) Amazon Macie

**S3.** An auditor asks to see how a security group's rules have changed over the last 90 days, and whether they complied with company rules at each point. Which service?
A) AWS Trusted Advisor B) AWS Config C) AWS CloudTrail D) Amazon CloudWatch

**S4.** A company has 20 AWS accounts. It must prevent every account, including its administrators, from using services outside an approved list. Which should it use?
A) IAM Identity Center B) AWS Security Hub C) IAM policies in each account D) Service Control Policies in AWS Organizations

**S5.** A public website is hit by a huge flood of traffic and by SQL-injection attempts. Which TWO services help? (Choose TWO)
A) AWS KMS B) Amazon Inspector C) AWS Shield D) Amazon Macie E) AWS WAF

<details>
<summary><b>Answers + why the others are wrong</b></summary>

**S1: D.** RDS is managed, so AWS patches the OS and engine.
- B ✗ Database users and data access are yours.
- C ✗ Network access rules are yours.
- A ✗ Encryption choices are yours (AWS provides the tools).

**S2: B.** GuardDuty analyzes VPC Flow Logs, DNS and CloudTrail for threats like contact with malicious IPs.
- C ✗ Inspector scans *software for known vulnerabilities*. It doesn't watch live behavior.
- D ✗ Macie looks for sensitive data in S3.
- A ✗ WAF filters incoming web requests; it doesn't detect a compromised instance calling out.

**S3: B.** Config keeps a *configuration timeline* and evaluates compliance rules.
- C ✗ CloudTrail would show the API call and *who* made a change, but not a compliance timeline of the resource's settings. (Classic trap.)
- D ✗ CloudWatch is metrics and alarms.
- A ✗ Trusted Advisor gives current recommendations, not 90-day history.

**S4: D.** SCPs set the maximum permissions for whole accounts, and even account admins can't override them.
- C ✗ An admin in that account could just edit the IAM policy.
- A ✗ Identity Center handles *sign-in*, not account-wide limits.
- B ✗ Security Hub *reports* findings; it doesn't block anything.

**S5: C, E.** Shield = DDoS (traffic flood). WAF = web attacks like SQL injection.
- D ✗ Macie = PII in S3. B ✗ Inspector = vulnerability scanning. A ✗ KMS = encryption keys.
</details>

---

## 🔥 End of module: hard test

Take the **[Day 2 hard test](tests/day2-hard-test.md)** now: 15 questions, 25 minutes, no notes. It's harder than the real exam on purpose, so don't worry if it stretches you. Log every miss in [my-mistakes.md](my-mistakes.md).

⚡ **Tomorrow:** before opening Day 3, take the **[warm-up on today's material](tests/warmup-day3.md)** (8 questions, 10 minutes).
