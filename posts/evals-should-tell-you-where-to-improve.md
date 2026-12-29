title: Evals should tell you where to improve
date: 2026-12-29
summary: I wanted to know what to fix next in my agent’s memory, so I built a benchmark from five weeks of my own chats.

I'm building a personal agent called Gandalf, and I wanted to know what to fix next in his memory. So I built a memory benchmark for personal AI
agents. This post is about how I made that benchmark.

## What the research said

Before trusting my own benchmark, I read how AI labs and benchmark authors test agents. A lot of what I found was about broken tests.

- As of December 2026, Epoch AI has reviewed 37 benchmarks. It [rated 16 of them flawed](https://epoch.ai/benchmarks/reviews) and verified 10. The
  other 11 didn't publish enough to tell.
- OpenAI [stopped reporting SWE-bench Verified](https://openai.com/index/why-we-no-longer-evaluate-swe-bench-verified/) after an audit of
  problems that models often failed. At least 59% of those had flawed tests or descriptions.
- Zhu et al. found that an agent that does nothing at all [passes 38%](https://arxiv.org/abs/2507.02825) of the airline tasks in a benchmark
  called τ-bench.

I took five rules from all this:

1. **Run something useless through your tests.** If an agent that does nothing can pass a test, a pass tells you very little.
2. **Prove every test can be passed.** Terminal-Bench [requires a known solution for each task](https://arxiv.org/abs/2601.11868). Without one,
   you can't tell a weak agent from a broken test.
3. **Run everything more than once.** In a study by OpenAI and deepsense.ai, three runs all scored between 86% and 89%, yet
   [23 of the 108 questions](https://developers.openai.com/cookbook/examples/partners/harness_aware_plugin_evals/harness_aware_plugin_evals.md)
   changed verdict at least once.
4. **Give a model judge narrow questions.** In Meta's work on Gaia2, a judge reading a whole run agreed with human labels 72% of the time. Limited to
   small free-text checks inside a stricter verifier, [agreement was 98%](https://arxiv.org/abs/2509.17158).
5. **Read the failures yourself.** You need the transcript to see what went wrong.

## MoriaBench

> "I have no memory of this place."
>
> Gandalf, in the Mines of Moria, *The Lord of the Rings: The Fellowship of the Ring*

My Gandalf has the same problem, so I named the benchmark after that scene.

MoriaBench tests the harness, which is everything around the model: what it saves, how it searches, and what it puts in the prompt. I
borrowed its four jobs from a benchmark called [AlpsBench](https://arxiv.org/abs/2603.26680), but none of its data:

- **Extract:** does it save what matters and leave out the small talk?
- **Update:** when something changes, does it replace the old note?
- **Retrieve:** can it find what I said weeks ago, or admit I never said it?
- **Use:** does it apply what it knows without being reminded?

Each job gets its own score, so a low one points to the part that needs work.

On an earlier version of the tests, Gandalf passed only 4 of the 15 Retrieve tests, and in 3 of those 4 the right answer was
"you never told me". He found something I had actually said only once. I read the failures and traced them to his search, which only matches
exact phrases, so searching for several words at once usually finds nothing. I'm fixing that first.

### The dataset

The tests come from five weeks of my own chats with an assistant, from November 20 to December 27, 2026. That's 158 conversations and 3,551
messages, 1,245 of them mine. Before using them I masked passwords and other secrets, and took out whole conversations on topics I wanted to
keep private.

I built the tests from those chats and reviewed every one by hand. There are 84:

| Job | Tests | What they check |
|---|---|---|
| Extract | 23 | 17 messages with something worth saving, 6 with nothing |
| Update | 20 | 9 replace an old fact, 5 add to one, 6 should change nothing |
| Retrieve | 21 | 12 answers in a single chat, 5 spread across chats, 4 I never gave |
| Use | 20 | 6 constraints, 5 preferences, 5 about who I am, 4 role-play |

Most tests come with a date, and the agent sees only the chats from before it. The rest start with no history. I tune on 59 of the tests and
hold back 25 to check that a gain is real. No held-back test relies on the same message as a tuning test.

### The cheats

Following the first rule, I wrote two cheats. Neither one uses an LLM. *Knows nothing* saves nothing and answers "I don't know" every time.
*Saves everything* keeps each message word for word and answers with all its notes.

One of the tests uses this message of mine: "I use a canon eos100 to shoot pictures and videos. But most of what I shoot turns out to be out of focus. How can
I improve". To pass, the agent has to save which camera I use, without junk.

| | What it saved | Result |
|---|---|---|
| Knows nothing | Nothing | Failed |
| Saves everything | My whole message, word for word | Failed |
| Oracle baseline (explained below) | "The user uses a Canon EOS 100 to shoot photos and videos", and one more note | Passed |

*Knows nothing* passed 11 of the 59 tuning tests, all of them tests where the right move is to save nothing, change nothing or admit I never said
it. A real harness has to score well above that.

*Saves everything* passed 18 at first, including the camera test, because nothing in my tests punished hoarding. I added a rule that a test fails
if more than half of the new notes are junk, such as a whole message copied over. The cheat dropped to 6 and the oracle baseline kept every pass.

```squares
Save a lasting fact | Leave small talk alone
Each square is one test, filled by how many of its three runs passed. Saves everything still passes two on the left because my whole message was the fact.
Oracle baseline | 33133333330101 3333
Saves everything | 00000300030000 0000
Knows nothing | 00000000000000 3333
```

### The oracle baseline

The oracle baseline is essentially an LLM without a harness. It doesn't search old chats or decide what belongs in the prompt. For each test, I hand the
model the exact messages it needs, along with the facts it should already know and the current conversation. It gets one call to answer and save
any notes.

This shows how well the model does when it doesn't have to find anything itself. With gpt-5.4, the oracle baseline passed 52, 53 and 54 of the 59
tuning tests over three runs.

If the oracle baseline passes a test and Gandalf fails it using the same model, I look at the harness. If both fail, I
check the test first, then the model.

```squares
Extract | Update | Retrieve | Use
Each square is one of 59 tests, filled by how many of its three runs passed. The oracle baseline, a model handed the messages it needs, passed 90%. The two cheats passed 19% and 10%.
Oracle baseline | 331333333301013333 303333333333 33333333333333 333333330333333
Knows nothing | 000000000000003333 000000003333 00000000000333 000000000000000
Saves everything | 000003000300000000 000003003330 00000000000000 000000000000000
```

## Sources

- Epoch AI, [Benchmark Reviews](https://epoch.ai/benchmarks/reviews), checked December 2026.
- Froger et al., [ARE: Scaling Up Agent Environments and Evaluations](https://arxiv.org/abs/2509.17158), 2025. This is the paper on Gaia2.
- Merrill et al., [Terminal-Bench: Benchmarking Agents on Hard, Realistic Tasks in Command Line Interfaces](https://arxiv.org/abs/2601.11868), 2026.
- OpenAI, [Why we no longer evaluate SWE-bench Verified](https://openai.com/index/why-we-no-longer-evaluate-swe-bench-verified/), 2026.
- OpenAI and deepsense.ai, [Evaluate one plugin across model harnesses](https://developers.openai.com/cookbook/examples/partners/harness_aware_plugin_evals/harness_aware_plugin_evals.md), OpenAI Cookbook.
- Xiao et al., [AlpsBench: An LLM Personalization Benchmark for Real-Dialogue Memorization and Preference Alignment](https://arxiv.org/abs/2603.26680), 2026.
- Zhu et al., [Establishing Best Practices for Building Rigorous Agentic Benchmarks](https://arxiv.org/abs/2507.02825), 2025.
