# Hands-On Labs (20 minutes each, free tier)

Seeing the real console makes service names stick. Each lab goes with a study day.

> ⚠️ **Safety rules (read first):**
> - Do **Lab 1 first**. It sets up a budget alert so you can't get a surprise bill.
> - **Delete everything** at the end of each lab (steps included).
> - Never share your password or access keys with anyone, including me.
> - New AWS accounts get free-tier credits/usage, but **always check the price shown** before creating anything.
> - **Can't create an account** (no card, etc.)? Skip the labs and watch a short console walkthrough on YouTube for each one instead. The exam doesn't require hands-on skills.

---

## Lab 1 (Day 1): Account + budget alert + look around (20 min)
**Concepts:** Regions, Free Tier, Budgets, Billing

1. Create a free account at aws.amazon.com (needs an email, phone and card).
2. Sign in as the **root user**. In the top-right, open the **Region** dropdown and look at the list. Pick the one nearest you (e.g., Asia Pacific (Mumbai) `ap-south-1`).
   - 💡 *Notice:* each Region has a code. Data stays in the Region you choose.
3. Search **"Budgets"** → **Create budget** → choose the **Zero spend budget** template → enter your email → Create.
   - 💡 *Exam link:* **AWS Budgets = alerts when cost crosses a limit.**
4. Search **"Billing and Cost Management"** → open **Cost Explorer**. It's empty for now, but this is where past spending is analyzed.
   - 💡 *Exam link:* **Cost Explorer = analyze past spend.** (Pricing Calculator is a separate website for *estimates*: open calculator.aws to see it.)

**Nothing to delete.** Budgets are free.

---

## Lab 2 (Day 2): Secure the root user + create an IAM user (20 min)
**Concepts:** root user, MFA, IAM users/groups/policies, least privilege

1. Top-right account name → **Security credentials** → **Assign MFA device** → use an authenticator app (Google Authenticator / Microsoft Authenticator).
   - 💡 *Exam link:* "Best practice for the root user?" → **enable MFA, don't use it daily.**
2. Search **IAM** → **User groups** → **Create group** named `Admins` → attach policy **AdministratorAccess**.
   - 💡 Notice the policy is a **JSON document** (click it to view). Permissions go on groups, not individuals.
3. **Users** → **Create user** → name `yourname-admin` → enable console access → add to the `Admins` group.
4. Copy the **sign-in URL** shown and log in as this new user from now on.
   - 💡 *Exam link:* IAM is **global**: notice the Region selector says "Global" on the IAM page.
5. Open **IAM → Roles** and look at the roles list. Roles are what services like EC2 use, instead of passwords.

**Nothing to delete.** IAM is free. Keep this user for later labs.

---

## Lab 3 (Day 3): S3 bucket + look at EC2 launch options (20 min)
**Concepts:** S3, storage classes, durability, EC2 instance types and pricing

**Part A: S3**
1. Search **S3** → **Create bucket** → give it a globally unique name (e.g., `abhi-study-2026-xyz`) → keep **Block all public access ON** → Create.
   - 💡 Bucket names are **globally unique**, but the bucket lives in **one Region**.
2. Open the bucket → **Upload** → any small photo → before you click Upload, expand **Properties** → look at the **Storage class** list (Standard, Intelligent-Tiering, Glacier…).
   - 💡 *Exam link:* this is the S3 storage class list from Day 3.
3. Click the uploaded object. Notice it has a URL. That's "object storage".
4. **Clean up:** select the object → Delete. Then select the bucket → Delete.

**Part B: EC2 (look, don't launch)**
1. Search **EC2** → **Launch instance**.
2. Scroll through **Instance type**: see `t3.micro` (general purpose), `c` (compute), `r` (memory) families.
3. Look at **Key pair**, **Network settings → Security group** (firewall rules: allow SSH/HTTP).
   - 💡 *Exam link:* Security Group = instance-level firewall.
4. Click **Cancel**. Don't launch. (Optional: on the left menu open **Spot Requests**, **Savings Plans** and **Reserved Instances** to see that these pricing models exist.)

---

## Lab 4 (Day 4): Explore the network + Trusted Advisor + support plans (15 min)
**Concepts:** VPC, subnets, AZs, Trusted Advisor, Support

1. Search **VPC** → **Your VPCs**. AWS created a **default VPC** for you.
2. Click **Subnets**: you'll see one subnet **per Availability Zone** (e.g., `ap-south-1a`, `1b`, `1c`).
   - 💡 *Exam link:* subnets live in **one AZ**. Multiple AZs = high availability.
3. Search **Trusted Advisor**: look at the categories (Cost optimization, Security, Fault tolerance, Performance, Service limits, Operational excellence). On a free plan, you only see the core checks.
4. Search **Support** → **Support plans** to compare plans in the console.

**Nothing to delete.**
