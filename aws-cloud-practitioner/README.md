# AWS Certified Cloud Practitioner (CLF-C02): 5-Day Plan

Your tutor's plan for passing in 5 days at 2–3 hours a day, starting from almost zero AWS knowledge.

**How it works, in one line:** learn a module, test yourself on it the same day (hard test), test yourself again the next morning (warm-up), then prove it on two mock exams.

---

## 1. Know the exam first

| Item | Detail |
|---|---|
| Exam code | **CLF-C02** |
| Questions | 65 (50 scored + 15 unscored, and you can't tell which are which) |
| Types | Multiple choice (1 correct) and multiple response (2 or more correct; the question says how many) |
| Time | 90 minutes, about 80 seconds a question |
| Passing score | **700 / 1000** (roughly 70%) |
| Penalty for guessing | **None.** Never leave a question blank |
| Cost | 100 USD (check your local price) |

### Domain weights: put your time where the marks are

| Domain | Weight | Covered on |
|---|---|---|
| 1. Cloud Concepts | 24% | Day 1 |
| 2. Security & Compliance | 30% | Day 2 |
| 3. Cloud Technology & Services | **34%** | Days 3, 4 and 5 |
| 4. Billing, Pricing & Support | 12% | Day 4 (plus EC2 pricing on Day 3) |

> Security plus Technology make up 64% of the exam. That's why they get the most days.

---

## 2. The daily loop

Every study day follows the same steps. The lesson file for each day links to everything in order.

| Step | Time | What you do |
|---|---|---|
| ⚡ **Warm-up** (Days 2–5) | 10 min | 8 questions on yesterday's material (plus a couple from earlier days), from memory |
| 📖 **Lesson** | 75–90 min | Read the day file. Say each key idea out loud in your own words |
| ✅🎯 **Recall quiz + scenario round** | 20–25 min | At the end of the lesson, without looking back |
| 🧪 **Lab** (optional) | 15–20 min | A short console tour in [hands-on-labs.md](hands-on-labs.md). Skip it if you're short on time |
| 🔥 **Hard test** | 25 min | 15 questions, harder than the real exam, with explanations for every wrong option |
| 📝 **Mistakes log** | 10 min | One line per miss in [my-mistakes.md](my-mistakes.md): *what I chose → what's right → why* |
| 🌙 **Memory hooks** | 5 min | Re-read the day's 🧠 Memory hooks before bed |

> **Why so many tests?** Pulling an answer out of your memory (retrieval practice) builds memory far better than re-reading, and it works best when spaced out over days. So every topic gets tested **four times**: the recall quiz and hard test on the same day, the warm-up the next morning, and the mock exam on Day 5. Getting questions wrong in practice is part of the method, not a bad sign.

---

## 3. The schedule

| Day | Time | Plan |
|---|---|---|
| **0** | 45 min | [day0-it-basics.md](day0-it-basics.md): plain-English IT basics (tonight, or at the start of Day 1) |
| **1** | ~2 h 45 min | [Day 1: Cloud concepts](day1-cloud-concepts.md) + [Day 1 hard test](tests/day1-hard-test.md) |
| **2** | ~3 h | [Warm-up](tests/warmup-day2.md) + [Day 2: Security & compliance](day2-security-compliance.md) + [hard test](tests/day2-hard-test.md) |
| **3** | ~3 h | [Warm-up](tests/warmup-day3.md) + [Day 3: Compute & storage](day3-compute-storage.md) + [hard test](tests/day3-hard-test.md) |
| **4** | ~3 h | [Warm-up](tests/warmup-day4.md) + [Day 4: Databases, networking, billing & support](day4-databases-networking-billing.md) + [hard test](tests/day4-hard-test.md) |
| **5** | ~3 h | [Warm-up](tests/warmup-day5.md) + [Day 5: Other services](day5-other-services-and-mock.md) + [hard test](tests/day5-hard-test.md) + **[Mock Exam A](tests/mock-exam-A.md)** |
| Day 5 evening or Day 6 morning | 30 min | Review every Mock A miss and apply the go/no-go rule (below) |
| **Exam day** | 30 min | 1–2 hours before the exam: [exam-morning warm-up](tests/warmup-exam-morning.md) + [cheat sheet](cheat-sheet.md) + [my mistakes](my-mistakes.md) |

> 📅 **Booking tip:** book the exam for **Day 6 or Day 7**, so you have your Mock A result before you sit it and a spare day if you need one. Rescheduling is free if you do it at least 24 hours before your appointment.

Not sure which services deserve deep study? [service-priority.md](service-priority.md) tags each one 🔴 must understand, 🟡 recognize, or ⚪ skip.

---

## 4. All the tests

All tests live in [tests/](tests/). Each has the answers and explanations hidden at the bottom.

| Test | When | Questions | Time | Target |
|---|---|---|---|---|
| ⚡ Warm-ups: [Day 2](tests/warmup-day2.md) · [Day 3](tests/warmup-day3.md) · [Day 4](tests/warmup-day4.md) · [Day 5](tests/warmup-day5.md) | Start of each day | 8 | 10 min | 6+ |
| 🔥 Hard tests: [Day 1](tests/day1-hard-test.md) · [Day 2](tests/day2-hard-test.md) · [Day 3](tests/day3-hard-test.md) · [Day 4](tests/day4-hard-test.md) | End of each day | 15 | 25 min | 11+ |
| 🔥 [Day 5 hard test](tests/day5-hard-test.md) | Day 5, before Mock A | 12 | 15 min | 9+ |
| 🏁 [Mock Exam A](tests/mock-exam-A.md) | Day 5 | 65 | 90 min | **49+ (75%)** |
| 🏁 [Mock Exam B](tests/mock-exam-B.md) | If Mock A was 42–48, or as extra practice | 25 | 35 min | **18+ (72%)** |
| ⚡ [Exam-morning warm-up](tests/warmup-exam-morning.md) | 1–2 hours before the exam | 10 | 10 min | Confidence check |

The hard tests and mocks are **harder than the real exam on purpose**: closer options and two-step scenarios. Each mock has a **score-by-day** table that tells you which lesson to re-read.

### 🚦 Go / no-go (after Mock A)

| Mock A score | Decision |
|---|---|
| **49+ / 65** | ✅ **Go.** Keep your exam date |
| **42–48** | 🟡 Re-read the day with the most misses, then take Mock B. **18+/25 → go**, otherwise move the exam 2–3 days later |
| **Below 42** | 🔴 Postpone 3–5 days (free if done at least 24 hours before), re-study your two weakest days, then retake both mocks |

For an independent check, also take AWS's free **official practice question set** on AWS Skill Builder.

---

## 5. Recent AWS changes the exam may not reflect yet

AWS changes faster than its exams. These lessons teach what the **exam** expects and flag the real-world change with a ⚠️ note.

| Topic | Real world (as of December 2026) | Answer on the exam |
|---|---|---|
| Support plans | New lineup since re:Invent 2025: Basic, Business Support+, Enterprise Support, Unified Operations. Developer, Business and Enterprise On-Ramp retire on 1 January 2027 | The **classic** plans: Basic, Developer, Business, Enterprise On-Ramp, Enterprise |
| Snow Family | Snowcone discontinued (November 2024), Snowmobile retired, Snowball Edge closed to new customers (November 2025) | "Huge data + slow network + deadline" → **Snowball Edge** |
| Migration tools | Migration Hub (November 2025) and Application Discovery Service closed to new customers; AWS now points to **AWS Transform** | **Application Discovery Service** (discover servers), **Migration Hub** (track migrations) |
| QuickSight and Amazon Q Business | QuickSight became part of **Amazon Quick** (late 2025); Q Business closed to new customers (July 2026) | **QuickSight** = dashboards; **Amazon Q Business** = ready-made AI assistant on company data |
| Root-only tasks | "Change the support plan" is no longer clearly on AWS's root-only list | Prefer **close the account** or **change the root email/password** |

---

## 6. Exam-day strategy

1. **Read the last line of the question first.** It tells you what's actually being asked.
2. **Watch the keywords** (they decide most answers):
   - "least operational overhead", "managed", "serverless" → pick the managed service (Lambda, Fargate, RDS, DynamoDB)
   - "most cost-effective" → think Spot, Savings Plans, S3 storage classes, right-sizing
   - "highly available" → Multi-AZ; "disaster recovery" / "global" → multi-Region
   - "customer's responsibility" → Shared Responsibility Model
3. **Eliminate the obviously wrong answers first.** Usually two are clearly wrong.
4. **Flag and move on** if you're stuck for more than 90 seconds. Come back at the end.
5. **Never leave anything blank.** There's no penalty for guessing.

---

## 7. Extra practice (optional, recommended)

- **AWS Skill Builder:** the free official *AWS Cloud Practitioner Essentials* course, and the free **official practice question set** (take it on Day 6 as an independent check).
- **AWS Free Tier account:** the 4 short labs in [hands-on-labs.md](hands-on-labs.md). Seeing the console helps the names stick.
- If you'd like one paid resource, a **full-length practice exam set** (Tutorials Dojo by Jon Bonso, or Stephane Maarek on Udemy) is the best value.

---

## 8. Files in this folder

| File | What it's for |
|---|---|
| [day0-it-basics.md](day0-it-basics.md) | Plain-English IT primer (servers, networks, databases) before Day 1 |
| `day1` … `day5` lesson files | Lessons, memory hooks, recall quiz and scenario round for each day |
| [tests/](tests/) | Warm-ups, end-of-module hard tests, Mock A and Mock B |
| [service-priority.md](service-priority.md) | Which services to learn deeply (🔴), recognize (🟡) or skip (⚪) |
| [hands-on-labs.md](hands-on-labs.md) | 4 short, free-tier-safe console labs |
| [cheat-sheet.md](cheat-sheet.md) | One-page revision sheet for the night before and exam morning |
| [my-mistakes.md](my-mistakes.md) | Your personal error log. **The most valuable file by Day 5** |

---

## 9. How to use me as your tutor

Come back to this session (or a new one) any time and ask things like:
- **"Mark my Day 2 hard test: 1 B,E · 2 C · 3 A …"** I'll mark it, explain each miss, and tell you what to re-read.
- "Mock A: 45/65. I missed 7, 12, 19, … What should I study before the exam?"
- "Quiz me on Day 3 with 10 new questions."
- "Explain security groups vs network ACLs like I'm new to this."
- "I got hard test question 14 wrong. Why is my answer wrong?"
- "Give me 20 rapid-fire 'which service?' questions."
