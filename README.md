# AI Systems, One Use Case at a Time

Small, tested programs that show how to design AI agents and AI features that hold up in real use. Each file solves one problem and matches a chapter of the book by Suchismita Sahu, Abhigya AI Lab.

Everything runs offline with plain Python 3.10 or newer. You need no API key and install nothing.

```bash
python -m chapters.ch11_refund_agent         # run one example
python -m unittest discover -s tests -t .    # run all the tests
```

Work out your own costs in any currency:

```bash
python -m chapters.ch02_cost --input 2 --output 10 --cached 0.2 --currency EUR
```

## What is here

| File in `chapters/` | What it shows |
| --- | --- |
| **Start here** | |
| `ch01_model_call.py` | Why the same question can get different answers |
| `ch02_cost.py` | Cost per task, prompt caching, the price of failures |
| `ch03_evaluation.py` | How sure you can be about a score, and comparing two versions |
| **Systems that answer** | |
| `ch04_help_desk.py` | Answer only with a quote that exists, or hand over |
| `ch05_policy_search.py` | Permission checks before search, two rankings joined |
| `ch06_invoices.py` | Arithmetic that catches misread numbers |
| `ch07_ask_database.py` | Running model-written SQL inside database limits |
| `ch08_multilingual.py` | Cleaning text in many scripts, finding the weakest language |
| `ch09_research.py` | Checking claims, counting independent sources |
| **Systems that act** | |
| `ch10_agent_loop.py` | The agent loop with step, token and repetition limits |
| `ch11_refund_agent.py` | The model proposes and code decides, approvals, idempotency |
| `ch12_memory.py` | Memory that can be corrected, expires and can be erased |
| `ch13_email_calendar.py` | Approval of the exact draft, and undo |
| `ch14_coding_agent.py` | A gate for changes made by a coding agent |
| `ch15_browser_agent.py` | A gate between an agent and a web page |
| `ch16_long_claim.py` | Saved steps that survive restarts |
| `ch17_events.py` | Duplicate, late and circular events |
| `ch18_many_agents.py` | What a team of agents does to cost, time and success |
| `ch19_tool_gateway.py` | Checks behind an MCP server |
| **Systems that listen and watch** | |
| `ch20_voice.py` | A time budget for speech, and what the caller heard |
| `ch21_meeting_notes.py` | Action items with evidence |
| `ch22_moderation.py` | Limits chosen from the price of each mistake |
| **Systems at scale** | |
| `ch23_traffic.py` | Token bucket, fair queue, Little's law |
| `ch24_gpu_memory.py` | Whether a model fits on a GPU, and for how many chats |
| `ch25_tune_or_prompt.py` | When a tuned model pays for itself |
| `ch26_overnight.py` | A batch job that can stop and carry on |
| `ch27_cut_the_bill.py` | Safe cache keys, cascades, savings that multiply |
| `ch28_finops.py` | Budgets held before spending, cost per success |
| `ch29_provider_down.py` | Circuit breaker and tested fallbacks |
| **Systems people can trust** | |
| `ch30_injection.py` | Limiting an agent that has read untrusted text |
| `ch31_privacy.py` | Hiding personal data, and deletion that is proved |
| `ch32_quality_alert.py` | Noticing a real drop in quality, by group |
| `ch33_release.py` | Releasing a new version to a few users first |
| **Putting it together** | |
| `ch35_full_design.py` | The numbers behind one full design |
| **For AI test engineers** | |
| `ch36_test_plan.py` | Ranking risks and finding those with no test |
| `ch37_test_data.py` | Holes and leaks in a test set |
| `ch38_judge.py` | Testing a model that scores answers |
| `ch39_agent_tests.py` | Path rules, planned tool faults, reliability over repeated runs |
| `ch40_release_report.py` | Turning results into stop, a person decides, or release |

Chapter 34 is about interviews and has no program.

## Practise

The `practice` folder has ten short exercises. Write your answer in the file, then check it:

```bash
python -m practice.check              # all exercises
python -m practice.check ex04         # one exercise
```

| Exercise | Chapter | Topic |
| --- | --- | --- |
| `ex01_history_cost` | 2 | What chat history costs |
| `ex02_launch_gate` | 3 | Deciding with a range, not a score |
| `ex03_numbers_in_quote` | 4 | Checking numbers against a source |
| `ex04_join_rankings` | 5 | Joining two search results |
| `ex05_refund_status` | 11 | Unknown, paid and failed payments |
| `ex06_latest_event` | 17 | Late and repeated events |
| `ex07_retry_wait` | 23 | Polite retries |
| `ex08_hold_money` | 28 | Reserving a budget |
| `ex09_bad_caught` | 38 | Testing a judge |
| `ex10_approval_first` | 39 | Checking an agent's path |

Solutions are in `practice/solutions`. Try for 20 minutes before you look.

## Please read before reusing

- These are teaching examples, not finished products. Banks, search and models are small stand-ins.
- There are no live model calls. Each example starts from what a model would have returned.
- `ch05` uses spelling overlap in place of an embedding model, so it handles typos and not meaning.
- `ch14` checks a change. It does not provide a sandbox.
- `ch19` shows the checks behind a tool server. Use an official MCP SDK for the protocol.
- `ch31` finds emails and phone numbers by pattern. It will miss other personal data.
- Prices are round practice numbers.

## The book

The book explains the reasoning, costs, failures, tests and interview questions behind each program. It is sold separately.

<!-- Add your sales link here before publishing. -->

## Contributing

Bug reports and fixes are welcome. Please add a test that fails without your change.

## Licence

The code is under the MIT licence. See `LICENSE`. The text of the book is not part of this repository or that licence.
