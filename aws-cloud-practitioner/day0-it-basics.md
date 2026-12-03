# Day 0: IT Basics in Plain English (45 minutes, do this first)

You can't understand AWS services until you understand the everyday IT things they replace. This file explains every technical word the other lessons use, with a real-life analogy for each.

> **Rule for this file:** don't memorize anything. Just read it once, slowly, and make sure each analogy makes sense to you. If one doesn't, ask me.

---

## 1. The big picture: what a company used to need

Imagine you open an online shoe shop. Before the cloud, you had to:
1. Buy **servers** (powerful computers) and put them in a cold room (a **data center**)
2. Connect them to the internet (**networking**)
3. Store your product photos and customer data (**storage** and **databases**)
4. Protect it all from hackers (**security**)
5. Pay for electricity, cooling, guards and repairs, even when nobody was shopping at 3 AM

**AWS rents you all of this over the internet, by the hour.** That's the entire idea of cloud computing. Every AWS service is one piece of that list, rented.

---

## 2. Computing words

| Word | Plain English | Analogy |
|---|---|---|
| **Server** | A computer whose job is to *serve* requests from other computers (e.g., sending you a web page) | A waiter who brings you what you ask for |
| **Data center** | A building full of servers with power, cooling and security | A huge warehouse full of waiters' kitchens |
| **Operating system (OS)** | The base software that runs a computer: Windows, Linux | The building's plumbing and electricity, which everything else depends on |
| **Patching** | Installing updates to fix bugs and security holes | Fixing the cracks in your walls before burglars find them |
| **Virtualization** / **Virtual machine (VM)** | Splitting one physical computer into many "pretend" computers | One big house divided into separate apartments |
| **Hypervisor** | The software that does the splitting and keeps the VMs apart | The landlord who builds the walls between apartments |
| **Instance** | AWS's word for one virtual machine you rent | Your rented apartment |
| **Container** | A lighter-weight package of an app and everything it needs to run, anywhere | A lunchbox: the meal plus utensils, ready to open anywhere |
| **Serverless** | You give AWS your code; AWS runs it only when needed. You never see or manage a server | Taking a taxi instead of owning a car. You don't care which car comes |
| **Scaling** | Handling more (or less) work | **Vertical** = a bigger kitchen. **Horizontal** = more kitchens |
| **Load balancer** | Spreads incoming visitors across many servers so none is overloaded | A restaurant host seating guests at different tables |

---

## 3. Storage and database words

| Word | Plain English | Analogy |
|---|---|---|
| **Storage** | Where files and data are kept | Cupboards |
| **Block storage** | A raw disk attached to one computer | The hard drive inside your laptop |
| **File storage** | A shared folder many computers can open at once | A shared office drive (the "S: drive") |
| **Object storage** | Store any file ("object") with a unique address (URL); nearly unlimited | A valet coat check: you hand in a coat, get a ticket, and get the exact coat back with that ticket |
| **Backup / Snapshot** | A copy of your data at a moment in time | A photo of your cupboard so you can rebuild it if it burns |
| **Database** | An organized system for storing and searching data | A super-fast, searchable filing cabinet |
| **Relational database (SQL)** | Data in tables with rows and columns that link to each other | Excel sheets that reference each other |
| **NoSQL database** | Flexible data, not strict tables; extremely fast at huge scale | Sticky notes with a label: grab any note instantly by its label |
| **Data warehouse** | A database built for *analyzing* huge amounts of historical data | A library archive used for research reports, not daily transactions |
| **Cache** | A small, super-fast copy of frequently used data | Keeping your most-used spices next to the stove instead of in the basement |

---

## 4. Networking words

| Word | Plain English | Analogy |
|---|---|---|
| **Network** | Computers connected so they can talk | A road system |
| **Internet** | The giant public network connecting the world | Public highways |
| **IP address** | A computer's number address on a network (e.g., 54.23.10.8) | A house's street address |
| **DNS** | Converts names like `amazon.com` into IP addresses | Your phone's contacts list: you tap "Mom", it dials the number |
| **Private network** | A network not reachable from the public internet | A gated community |
| **Subnet** | A smaller section of a network | One street inside the gated community |
| **Public subnet** | A section that can reach the internet | Street with a gate to the highway |
| **Private subnet** | A section hidden from the internet | Inner street with no outside gate (where you keep the database) |
| **Gateway** | The entry/exit point between two networks | The community's main gate |
| **Firewall** | Rules about which traffic is allowed in or out | A security guard with a guest list |
| **Latency** | Delay. How long data takes to travel | Delivery time. Closer warehouse means faster delivery |
| **Bandwidth** | How much data can travel at once | How many lanes the highway has |
| **CDN (Content Delivery Network)** | Copies of your website's images and videos stored in many cities so users get them from nearby | Local Amazon delivery hubs instead of shipping everything from one warehouse |
| **VPN** | An encrypted private tunnel over the public internet | A secret armored tunnel under the public highway |
| **On-premises ("on-prem")** | Your own servers in your own building | Owning your house vs renting (cloud) |

---

## 5. Security words

| Word | Plain English | Analogy |
|---|---|---|
| **Authentication** | Proving *who* you are (password, fingerprint) | Showing your ID at the door |
| **Authorization** / **Permissions** | What you're *allowed* to do once inside | Your hotel key card only opens your room, not every room |
| **MFA (multi-factor authentication)** | Password **plus** a code from your phone | A door with a key *and* a PIN pad |
| **Encryption** | Scrambling data so only someone with the key can read it | Writing in secret code |
| **Encryption at rest** | Data scrambled while stored | A locked safe |
| **Encryption in transit** | Data scrambled while moving across a network (HTTPS) | An armored truck |
| **Encryption key** | The secret used to lock and unlock data | The actual key to the safe |
| **DDoS attack** | Flooding a website with fake traffic until it crashes | 10,000 fake customers blocking the shop door |
| **Vulnerability** | A weakness attackers could exploit | An unlocked window |
| **Least privilege** | Give people only the access they need, nothing more | The cleaner gets the hallway key, not the safe key |
| **Compliance** | Following laws and industry rules (e.g., for banking or health data) | Passing a health inspection |
| **Audit log** | A record of who did what and when | CCTV footage plus a visitor sign-in book |

---

## 6. Software and money words

| Word | Plain English |
|---|---|
| **API** | A defined way for programs to talk to each other. Everything in AWS is done through API calls, even clicking in the console |
| **Application (app)** | The software your customers use (your shoe shop website) |
| **Infrastructure** | Everything underneath the app: servers, storage, network |
| **Infrastructure as Code (IaC)** | Writing your infrastructure setup as a file so it can be created automatically and identically every time, like a recipe |
| **Decoupling** | Splitting an app into parts so one part failing doesn't crash the rest |
| **CapEx (capital expense)** | Big upfront purchases (buying servers) |
| **OpEx (operational expense)** | Ongoing pay-as-you-go costs (renting cloud) |
| **SaaS / PaaS / IaaS** | Software / Platform / Infrastructure *as a Service*: how much the provider manages for you (Day 1 explains this) |
| **Machine Learning (ML)** | Software that learns patterns from data instead of following hand-written rules |
| **Generative AI** | AI that creates new text, images or code (like ChatGPT or Claude) |

---

## 7. How AWS questions are actually written

The exam is **not** a technical test. You'll never write code or configure anything. Almost every question is:

> "A company wants to **[business need]**. Which AWS service / option should they use?"

So your job across the next 5 days is to build a mental map of **need → service**. That's it. The rest of the files are organized exactly that way.

---

## ✅ Quick check (no score, just make sure these make sense)

Say each answer out loud:
1. What's the difference between a server and a data center?
2. Why is "serverless" like taking a taxi?
3. Object storage is like a coat check. Why?
4. What does DNS do?
5. What's the difference between authentication and authorization?
6. What's the difference between a public and private subnet?
7. Why is buying servers CapEx but renting cloud OpEx?

If any of these felt fuzzy, re-read that section, or ask me to explain it differently.
