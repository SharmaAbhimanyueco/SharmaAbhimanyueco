# AWS Certified Cloud Practitioner (CLF-C02): 5-Day Plan

Your tutor's plan for passing in 5 days at 2–3 hours a day.

## 1. Know the exam first

| Item | Detail |
|---|---|
| Exam code | **CLF-C02** |
| Questions | 65 (50 scored + 15 unscored, and you can't tell which are which) |
| Types | Multiple choice (1 correct) and multiple response (2+ correct, the question says how many) |
| Time | 90 minutes, which is plenty: about 80 seconds a question |
| Passing score | **700 / 1000** (roughly 70%) |
| Penalty for guessing | **None.** Never leave a question blank |
| Cost | 100 USD (check your local price) |

### Domain weights: put your time where the marks are

| Domain | Weight | Covered on |
|---|---|---|
| 1. Cloud Concepts | 24% | Day 1 |
| 2. Security & Compliance | 30% | Day 2 |
| 3. Cloud Technology & Services | **34%** | Days 3–4 |
| 4. Billing, Pricing & Support | 12% | Day 4 |

> Security plus Technology make up 64% of the exam. That's why they get the most days.

## 2. The 5-day schedule

Each day has a lesson file. Work through it in this order:
**Read → Memory hooks → Self-check quiz → Fix what you got wrong.**

| Day | Hours | Lesson file | Goal |
|---|---|---|---|
| 1 | 2–2.5 | [day1-cloud-concepts.md](day1-cloud-concepts.md) | Cloud benefits, Well-Architected Framework, CAF, migration (7 Rs), global infrastructure |
| 2 | 2.5–3 | [day2-security-compliance.md](day2-security-compliance.md) | Shared Responsibility Model, IAM, security services, compliance |
| 3 | 3 | [day3-core-services.md](day3-core-services.md) | Compute, storage, databases, networking |
| 4 | 2.5–3 | [day4-more-services-and-billing.md](day4-more-services-and-billing.md) | Analytics, AI/ML, integration, management tools, **billing, pricing and support** |
| 5 | 3 | [day5-mock-exam.md](day5-mock-exam.md) + [cheat-sheet.md](cheat-sheet.md) | Full mock exam, review weak spots, final revision |

### Daily rhythm (about 2.5 hours)
1. **0:00–1:30** Read the lesson. Say each key idea out loud in your own words.
2. **1:30–2:00** Take the self-check quiz at the end of the file **without looking back**.
3. **2:00–2:30** Check your answers. For each wrong one, write a single line in [my-mistakes.md](my-mistakes.md): *what I thought → what's right → why*.
4. **Before bed (10 min):** Re-read that day's "Memory hooks" box.

### Extra practice (optional, highly recommended)
- **AWS Skill Builder:** the free official *Cloud Practitioner Essentials* course and the free **official practice question set** (20 questions). Do the practice set on the evening of Day 4.
- **AWS Free Tier account:** spend 15 minutes clicking around the console (IAM, S3, EC2, Billing dashboard). Seeing the console helps names stick.
- If you have money for one extra resource, get a **full-length practice exam set** (Tutorials Dojo/Jon Bonso or Stephane Maarek on Udemy). Aim for 80%+ before you sit the exam.

## 3. Exam-day strategy

1. **Read the last line of the question first.** It tells you what's actually being asked.
2. **Watch the keywords** (they decide most answers):
   - "least operational overhead", "managed", "serverless" → pick the managed service (Lambda, Fargate, RDS, DynamoDB)
   - "most cost-effective" → think Spot, Savings Plans, S3 storage classes, right-sizing
   - "highly available" → Multi-AZ; "disaster recovery" / "global" → Multi-Region
   - "customer's responsibility" → Shared Responsibility Model
3. **Eliminate the obviously wrong answers first.** Usually two are clearly wrong.
4. **Flag and move on** if you're stuck for more than 90 seconds. Come back at the end.
5. **Never leave anything blank.**

## 4. Files in this folder

| File | What it's for |
|---|---|
| `day1` … `day5` | Lessons, memory hooks and quizzes |
| [cheat-sheet.md](cheat-sheet.md) | One-page "service → what it does" list for last-minute revision |
| [my-mistakes.md](my-mistakes.md) | Your personal error log. **This is the most valuable file by Day 5** |

## 5. How to use me as your tutor

Come back to this session (or a new one) any time and ask things like:
- "Quiz me on Day 2 with 10 new questions"
- "Explain the difference between Security Groups and NACLs like I'm 10"
- "I got question 14 wrong, why?"
- "Give me 20 rapid-fire service-name questions"
