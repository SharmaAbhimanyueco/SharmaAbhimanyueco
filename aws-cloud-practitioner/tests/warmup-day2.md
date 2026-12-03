# ⚡ Warm-up for Day 2: yesterday's material (Day 1)

**8 questions · 10 minutes · no notes.** Do this before you open [Day 2](../day2-security-compliance.md).

Why bother? Pulling an answer out of memory a day later, just as you start to forget it, is one of the strongest ways to make it stick. Don't look anything up. Guess if you have to.

**Score:** 6+ → start today's lesson · 5 or fewer → first spend 5 minutes re-reading the 🧠 Memory hooks in [Day 1](../day1-cloud-concepts.md), then start. Log misses in [my-mistakes.md](../my-mistakes.md).

---

**Q1.** A company stops buying servers up front and instead pays each month for what it uses. Which advantage of cloud computing is this?
- A) Go global in minutes
- B) Trade fixed expense for variable expense
- C) Increase speed and agility
- D) Stop guessing capacity

**Q2.** How should a company make its application keep running if one data center fails?
- A) Use larger EC2 instances
- B) Run more instances in the same Availability Zone
- C) Deploy across multiple Availability Zones in the Region
- D) Use more edge locations

**Q3.** Which service uses edge locations to deliver content to users around the world with low latency?
- A) Amazon EC2
- B) Amazon VPC
- C) AWS Outposts
- D) Amazon CloudFront

**Q4.** Which Well-Architected pillar focuses on reducing the environmental impact of running workloads?
- A) Cost Optimization
- B) Sustainability
- C) Performance Efficiency
- D) Reliability

**Q5.** A company moves an application to EC2 without changing it. Which migration strategy is this?
- A) Rehost
- B) Refactor
- C) Repurchase
- D) Retire

**Q6.** Which AWS CAF perspective focuses on training, culture and organizational change?
- A) Platform
- B) Governance
- C) Business
- D) People

**Q7.** A company needs AWS services running inside its own data center, because the data must stay on site and close to its local systems. Which option fits?
- A) AWS Outposts
- B) AWS Local Zones
- C) AWS Wavelength
- D) Amazon CloudFront

**Q8.** Which TWO factors should a company consider when choosing an AWS Region? (Choose TWO)
- A) Laws about where its data must be stored (compliance)
- B) How many IAM users each Region allows
- C) How close the Region is to its customers (latency)
- D) Which Region its support plan covers
- E) Which Region AWS Organizations is turned on in

---

<details>
<summary><b>Answers</b></summary>

| # | Answer | Why |
|---|---|---|
| 1 | B | Up-front purchases (fixed) become pay-as-you-go bills (variable). |
| 2 | C | Each AZ is a separate data center (or group of them). Spreading across AZs survives one failing. Bigger instances or more of them in one AZ don't. |
| 3 | D | CloudFront is the CDN that caches content at edge locations. Outposts are racks in your own building, not a delivery network. |
| 4 | B | Sustainability = environmental impact. Cost Optimization is about money, even though using less often helps both. |
| 5 | A | Rehost = lift-and-shift, no changes. Refactor means rewriting. |
| 6 | D | People = skills, training, culture, organization. |
| 7 | A | Outposts = AWS hardware installed in your own data center. Local Zones are AWS-run sites in big cities, not inside your building. |
| 8 | A, C | The four Region factors are compliance, proximity (latency), service availability and pricing. IAM, Organizations and support plans are global or account-wide, so they don't depend on the Region. |

</details>
