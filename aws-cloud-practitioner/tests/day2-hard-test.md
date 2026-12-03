# 🔥 Day 2 Hard Test: Security & Compliance

**15 questions · 25 minutes · no notes.** Take it at the end of Day 2. Security is 30% of the exam, so this test matters.

These questions are **harder than the real exam on purpose**: close options, two-part scenarios and "Choose TWO" questions.

**Scoring:** 11+ = strong · 8–10 = re-read the lesson sections behind your misses · below 8 = re-read section 2.3 (the "which service does what" table) and the memory hooks tonight. Log every miss in [my-mistakes.md](../my-mistakes.md).

---

**Q1.** A company stores customer orders in Amazon DynamoDB. Under the shared responsibility model, which TWO are the company's responsibility? (Choose TWO)
- A) Patching the database software
- B) Controlling who can access the table, using IAM policies
- C) Replacing failed storage hardware
- D) Scaling the servers that run DynamoDB
- E) Classifying the data and choosing encryption options, such as which KMS key to use

**Q2.** AWS calls some controls "shared": AWS applies the control to its infrastructure, and the customer applies it to their own systems. Which of these is a shared control?
- A) Physical and environmental controls
- B) Data center access logging
- C) Patch management
- D) Routing data within the customer's own security zones

**Q3.** The only IAM administrator in an AWS account accidentally removes all of their own permissions. No other IAM user has administrator access. How should this be fixed?
- A) Sign in as the root user and restore the IAM permissions
- B) Open a case with AWS Support and ask them to restore the permissions
- C) Use AWS Trusted Advisor to undo the change
- D) Create a new AWS account and move all workloads to it

**Q4.** An external auditing firm has its own AWS account. Its auditors need read-only access to resources in your account for two weeks. What is the MOST secure approach?
- A) Create an IAM user for the auditors and email them the password
- B) Share the root user credentials and change the password after two weeks
- C) Create access keys for an administrator user and send them to the auditors
- D) Create an IAM role with read-only permissions that the auditing firm's AWS account is allowed to assume

**Q5.** An IAM user belongs to two groups. One group's policy allows `s3:DeleteObject` on a bucket. The other group's policy explicitly denies `s3:DeleteObject` on the same bucket. What happens when the user tries to delete an object?
- A) It's allowed, because one policy allows it
- B) It's denied, because an explicit deny always overrides an allow
- C) Whichever policy was attached most recently wins
- D) The user is asked which group's permissions to use

**Q6.** A security team wants to (1) be alerted when an EC2 instance shows signs of compromise, such as cryptocurrency mining or contact with known malicious IP addresses, and (2) find instances running software with known vulnerabilities (CVEs). Which TWO services meet these needs? (Choose TWO)
- A) Amazon Inspector
- B) Amazon Macie
- C) AWS Artifact
- D) Amazon GuardDuty
- E) AWS Shield Standard

**Q7.** Last night, someone changed a security group rule to allow SSH from the whole internet. The security team needs to know (1) which IAM user made the change and (2) what the rule looked like before the change. Which TWO services provide this? (Choose TWO)
- A) Amazon CloudWatch
- B) AWS CloudTrail
- C) AWS Config
- D) AWS Trusted Advisor
- E) Amazon Inspector

**Q8.** A company's compliance policy says encryption keys must be stored in dedicated, single-tenant hardware security modules (HSMs) that only the company controls. Which service meets this requirement?
- A) AWS KMS with customer managed keys
- B) AWS Secrets Manager
- C) AWS CloudHSM
- D) AWS Certificate Manager

**Q9.** An application stores a database password. The password must be rotated automatically every 30 days, with as little custom work as possible. Which service is the BEST fit?
- A) AWS Systems Manager Parameter Store
- B) AWS KMS
- C) An encrypted file in Amazon S3
- D) AWS Secrets Manager

**Q10.** Which statement about AWS Shield is correct?
- A) Shield Standard must be turned on manually for each resource
- B) Shield Standard protects every AWS customer automatically, at no extra cost
- C) Shield Advanced is included free with the Business support plan
- D) Shield blocks SQL-injection attacks against web applications

**Q11.** Requests to a company's Application Load Balancer include a known malicious text string in the URL, and a few IP addresses send thousands of requests per minute. The company wants to block the malicious requests and limit the flooding IP addresses. Which service should it use?
- A) AWS WAF
- B) Network ACLs
- C) Security groups
- D) AWS Shield Standard

**Q12.** A healthcare company must accept a Business Associate Addendum (BAA) with AWS before storing protected health information. Where does it review and accept this agreement?
- A) AWS Audit Manager
- B) AWS Trusted Advisor
- C) AWS Artifact
- D) AWS Organizations

**Q13.** Which statement about Service Control Policies (SCPs) in AWS Organizations is correct?
- A) SCPs grant permissions to IAM users in member accounts
- B) SCPs apply only to the root user of each member account
- C) SCPs remove the need for IAM policies
- D) SCPs set the maximum permissions available in an account; users still need IAM policies to be allowed to do anything

**Q14.** A company's 300 employees sign in with Microsoft Active Directory. They need single sign-on to 15 AWS accounts and several business apps, using their existing corporate credentials. Which service should the company use?
- A) Amazon Cognito
- B) AWS IAM Identity Center
- C) A separate IAM user for each employee in every account
- D) AWS Secrets Manager

**Q15.** A company wants to run a penetration test against its own EC2 instances and RDS databases. What is the correct approach?
- A) Run the test without asking AWS first, following AWS's penetration testing policy for permitted services
- B) Submit a request and wait for written approval from AWS before testing
- C) Don't test, because penetration testing isn't allowed on AWS
- D) Hire AWS Professional Services, because customers aren't allowed to test their own resources

---

<details>
<summary><b>Answers + why each wrong option is wrong (only after you finish!)</b></summary>

**Q1 → B, E**
- ✅ B: Access management (IAM) is always the customer's job.
- ✅ E: Your data, how it's classified, and your encryption choices are yours.
- ✗ A, C, D: DynamoDB is fully managed and serverless. AWS patches the software, replaces hardware and runs the servers.

**Q2 → C**
- ✅ C: The shared controls are patch management, configuration management, and awareness and training. AWS patches its infrastructure; you patch your guest OS and apps.
- ✗ A: An *inherited* control. AWS handles it completely, and customers inherit it.
- ✗ B: Done only by AWS.
- ✗ D: A *customer-specific* control.

**Q3 → A**
- ✅ A: Restoring IAM permissions when everyone is locked out is one of the few tasks that needs the root user.
- ✗ B: AWS Support doesn't change the IAM permissions in your account for you.
- ✗ C: Trusted Advisor makes recommendations; it can't change IAM.
- ✗ D: Far too drastic, and unnecessary.

**Q4 → D**
- ✅ D: A cross-account role gives temporary credentials. No long-term secrets are shared, and you can delete the role when the audit ends.
- ✗ A: Long-term credentials, sent by email.
- ✗ B: Never share the root user.
- ✗ C: Long-term keys with far too much power, which breaks least privilege.

**Q5 → B**
- ✅ B: IAM's rule: an explicit deny always wins. Anything not allowed is denied by default.
- ✗ A: An allow never beats an explicit deny.
- ✗ C: The order policies were attached doesn't matter.
- ✗ D: IAM evaluates all policies together; there's no choosing.

**Q6 → A, D**
- ✅ A: Inspector scans for known software vulnerabilities (need 2).
- ✅ D: GuardDuty detects threats and signs of compromise in your logs (need 1).
- ✗ B: Macie finds sensitive data in S3.
- ✗ C: Artifact provides compliance reports.
- ✗ E: Shield protects against DDoS attacks.

**Q7 → B, C**
- ✅ B: CloudTrail records the API call, including who made it and when.
- ✅ C: Config keeps the configuration history, so you can see the rule before and after.
- ✗ A: CloudWatch is metrics, logs and alarms. It won't tell you who changed the rule or what it looked like before.
- ✗ D: Trusted Advisor may flag the open SSH port today, but it doesn't show who did it or what changed.
- ✗ E: Inspector scans for software vulnerabilities.

**Q8 → C**
- ✅ C: CloudHSM gives you your own dedicated HSMs, and only you control the keys.
- ✗ A: The trap. With customer managed keys you control the key policies, but KMS runs on HSMs that AWS manages and that serve many customers.
- ✗ B: Secrets Manager stores secrets such as passwords; it isn't an HSM.
- ✗ D: Certificate Manager provides SSL/TLS certificates.

**Q9 → D**
- ✅ D: Secrets Manager has built-in automatic rotation, including ready-made rotation for Amazon RDS databases.
- ✗ A: The trap. Parameter Store can store encrypted values, but it has no built-in automatic rotation.
- ✗ B: KMS manages encryption keys, not passwords.
- ✗ C: No rotation; you'd have to build everything yourself.

**Q10 → B**
- ✅ B: Shield Standard is always on for everyone, for free.
- ✗ A: There's nothing to turn on.
- ✗ C: Shield Advanced is a separate paid subscription.
- ✗ D: SQL injection is blocked by AWS WAF.

**Q11 → A**
- ✅ A: WAF can match text inside web requests, and its rate-based rules limit how many requests one IP address can send.
- ✗ B: NACLs filter by IP address and port only. They can't read the contents of a web request or limit request rates.
- ✗ C: Security groups also work only with IPs and ports, and they can't even deny traffic.
- ✗ D: Shield Standard automatically absorbs network-level DDoS attacks, but you can't write your own request rules in it.

**Q12 → C**
- ✅ C: Artifact has two parts: compliance *reports* and *agreements*, such as the BAA.
- ✗ A: The trap. Audit Manager collects evidence about *your own* AWS usage for audits; it doesn't hold AWS's agreements.
- ✗ B: Trusted Advisor gives best-practice recommendations.
- ✗ D: Organizations manages multiple accounts.

**Q13 → D**
- ✅ D: SCPs are guardrails. They only *limit*, and IAM must still allow an action.
- ✗ A: SCPs never grant permissions.
- ✗ B: They affect every user and role in a member account, including its root user.
- ✗ C: IAM policies are still needed to allow actions.

**Q14 → B**
- ✅ B: IAM Identity Center gives employees single sign-on across AWS accounts and apps, and it connects to Active Directory.
- ✗ A: The trap. Cognito is for *your app's customers*, not employees signing in to AWS accounts.
- ✗ C: That's 4,500 IAM users to manage, with no single sign-on.
- ✗ D: Secrets Manager stores secrets; it doesn't sign people in.

**Q15 → A**
- ✅ A: Customers can test permitted services such as EC2 and RDS without asking first, as long as they follow AWS's policy.
- ✗ B: AWS used to require approval, but it no longer does for permitted services.
- ✗ C: Testing is allowed for many services.
- ✗ D: You can test your own resources yourself.
- 💡 Some activities, such as DDoS simulations, follow separate rules.

</details>
