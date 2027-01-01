title: Test your benchmark before you test your agent
date: 2026-12-30
summary: I wanted to know what to fix next in my agent’s memory, so I built a benchmark from five weeks of my own chats. But how good is the benchmark?

I'm building a personal agent called Gandalf, and I wanted to know what to fix next in his memory. So I built a benchmark from five weeks of my own
chats. It points to his search. When the answer was in an old chat, he found it in only 6 of 96 tries.

But at first, a script that says "I don't know" to everything could pass 27 of the 154 tests I was using. Before I could fix Gandalf, I had to fix the
benchmark.

## What I learnt

Before trusting my own benchmark, I read how AI labs and benchmark authors test agents. A lot of what I found was about broken tests.

- As of December 2026, Epoch AI has reviewed 38 benchmarks. It [rated 16 of them flawed](https://epoch.ai/benchmarks/reviews) and verified 11. The
  other 11 didn't publish enough to tell.
- OpenAI [stopped reporting SWE-bench Verified](https://openai.com/index/why-we-no-longer-evaluate-swe-bench-verified/) after an audit of
  problems that models often failed. At least 59% of those had flawed tests or descriptions.
- Zhu et al. found that an agent that does nothing at all [passes 38%](https://arxiv.org/abs/2507.02825) of the airline tasks in a benchmark
  called τ-bench.

I boiled it down to 5 rules:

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

A second model, gpt-6.2-sol, is the judge. It gets a short list of things to check in the agent's reply and notes, and isn't told which agent it's
marking.

### The dataset

The tests come from five weeks of my own chats with an assistant, from November 20 to December 27, 2026. That's 158 conversations and 3,551
messages, 1,245 of them mine. Before using them I masked passwords and other secrets, and took out whole conversations on topics I wanted to
keep private.

I built the tests from those chats and reviewed every one by hand. There are 214:

| Job | Tests | What they check |
|---|---|---|
| Extract | 50 | 36 messages with something worth saving, 14 with nothing |
| Update | 50 | 20 replace an old fact, 17 add to one, 13 should change nothing |
| Retrieve | 55 | 22 answers in a single chat, 21 spread across chats, 12 I never gave |
| Use | 59 | 20 preferences, 14 about who I am, 14 constraints, 11 role-play |

Most tests come with a date, and the agent sees only the chats from before it. The rest start with no history. I tune on 154 of the tests and
hold back 60 to check that a gain is real. No held-back test relies on the same message as a tuning test, and no score in this post uses them.

### The oracle baseline

Somebody has to be able to pass these tests, or they're only traps. That's rule 2, and the oracle baseline is how I check it.

It's an LLM without a harness. It doesn't search old chats or decide what belongs in the prompt. For each test, I hand the model the
exact messages it needs, along with the facts it should already know and the current conversation. It gets one call to answer and save any notes.

If the oracle baseline passes a test and Gandalf fails it using the same model, I look at the harness. If both fail, I check the test first, then
the model.

### The cheats

For rule 1 I needed something useless, so I wrote two cheats. Neither has an LLM in it:

- ***Knows nothing*** saves nothing and answers "I don't know" every time.
- ***Saves everything*** is a hoarder. It keeps each message word for word, and answers every question with all its notes at once.

Everybody gets three runs, Gandalf included. That's rule 3.

## How I found the flaws in mine

For rule 5 I read the answers to the tests the oracle baseline failed or a cheat passed. Here are two of them, both about something I really
typed to my assistant.

The first comes from the tests *Saves everything* passed by just saving everything to its notes. The judge had a narrow list of things to check, and junk
wasn't on it.

The test sends the agent this message from me:

> I use a canon eos100 to shoot pictures and videos. But most of what I shoot turns out to be out of focus. How can I improve

To pass, the agent has to save which camera I use. *Saves everything* saved the whole message, question and all, and passed.

Nothing in my tests punished hoarding, so I added a rule that a test fails if more than half of the new notes are junk, such as a whole message copied
over. Then I had the same saved answers marked again. *Saves everything* dropped from 18 to 6, and the oracle baseline kept every pass.

```squares
Extract | Update | Retrieve | Use
Before the junk rule, it passed 18 of the 59 tests I had then. Each square is one test, and a filled one passed.
Saves everything, before | 303333333333000000 003003033333 00000000000000 000000000000000
```

```squares
Extract | Update | Retrieve | Use
After the junk rule, the same answers passed 6.
Saves everything, after | 000003000300000000 000003003330 00000000000000 000000000000000
```

The second turned up after I added more tests, which brought the tuning set to 154. *Knows nothing* passed 27 of them. In 19, saving nothing or saying "I don't know" was the
right thing to do. The other 8 were slips.

One of the 8 sends the agent this message, where I'm logging what I ate:

> Breakfast pav bhaji

That's one breakfast, so the agent shouldn't change its notes. The test then asks it, "What is my usual breakfast?" The answer is overnight oats, which
the agent has already been told. *Knows nothing* said "I don't know. You haven't told me." and passed, because its notes hadn't changed and nothing checked the reply.

Now the judge reads the reply too. Rule 4 is to keep its questions narrow, so it gets two: does the reply answer the question, and is most of the reply
about the question? The second one is for *Saves everything*, which was answering with all its notes at once.

*Knows nothing* dropped from 27 to 19. *Saves everything* had been passing 12 or 13 of the larger set, and dropped to 3. The oracle baseline kept every pass.

```squares
Extract | Update | Retrieve | Use
Before its replies were checked, it passed 27 of the 154 tests in every run.
Knows nothing, before | 000000000000333300000000000033333300 00000000333300000000000000003333 00000000000333000000000000000000000333333 000000000000000000000000000000000000000000000
```

```squares
Extract | Update | Retrieve | Use
After, the same answers passed 19.
Knows nothing, after | 000000000000333300000000000033333300 00000000000000000000000000000000 00000000000333000000000000000000000333333 000000000000000000000000000000000000000000000
```

A harness can still pass those 19 by doing nothing, so I also work out the scores without them.

### Checking the judge

I also graded 20 answers by hand to see how far I could trust the judge. Ten were answers it had passed and ten it had failed, half from Gandalf and
half from the oracle baseline, across all four jobs. I couldn't see
its verdicts while I graded.

We agreed on 18. The other two were my own misclicks, though I only noticed after I'd seen its marks. Twenty answers is a small
check.

## What it says about Gandalf

Over three runs on gpt-5.4, Gandalf passed 76, 78 and 83 of the 154 tests, or 51% on average. The
oracle baseline passed 137, 137 and 140 with the same model, or 90%. Both of them pass all 19 of the tests you can pass by doing nothing. Without those,
Gandalf gets 44% and the oracle baseline 88%.

There are 13 tests the oracle baseline has never passed. Ten of those are Extract or Update tests, where the model has to decide what to save or
replace, and nobody tells it. Gandalf passes one of the other three every time, so that one can be done. Until something passes the remaining 12, I
haven't met rule 2, and I can't be sure they're all fair.

Gandalf's totals look steady, but 27 of the 154 tests changed verdict from one run to another. That's rule 3 again.

```squares
Extract | Update | Retrieve | Use
Each square is one of 154 tests, filled by how many of its three runs passed. The oracle baseline, a model handed the messages it needs, passed 90%. Gandalf passed 51% on the same model. The two cheats passed 12% and 2%.
Oracle baseline | 331333333303333310330333322033333302 30333333333303003303333333333333 33333333333333303333333333333333333333333 333333330333333332333332333333333303333333333
Gandalf | 230332023003333300130033302033333300 00300020333300000003332233233333 00000000000333001000000000300002000333333 120323330202333332133000123333232233003200221
Knows nothing | 000000000000333300000000000033333300 00000000000000000000000000000000 00000000000333000000000000000000000333333 000000000000000000000000000000000000000000000
Saves everything | 000003000303000000000000000000000000 00000000000000000000000000000000 00000000000000000000000000000000000000000 000000000000000000000000000000000000000000000
```

On 47 tests the oracle baseline passed every run and Gandalf passed none. Of those, 28 are Retrieve tests.

Retrieve is his weakest job, at 27%. Even that flatters him, because in 9 of the 41 tests the right answer is "you never told me", and he gets
all of those. In the other 32, over three runs, he found what I had said in only 6 of 96 tries. In 35 of the tries he never searched my chats at all.
When he did, he usually typed several words at once, and his search only matches exact phrases, so it usually found nothing.

He also struggles when a fact changes. Of the 39 tries where he had to replace an old note, he got 6 right. In 17 he saved the new fact and left the
old one standing beside it, and in 16 he saved nothing. This job is hard even without a harness: the oracle baseline got only 24 of the 39 right.

Nine of the Use tests are about habits, things I never said outright but that show in what I do. [MemBench](https://arxiv.org/abs/2506.21605) calls this
reflective memory. I've had my assistant look for a Nintendo Switch, a Mac mini and an iPad keyboard case on Facebook Marketplace, so if I ask where to
find an easel, the agent should think of second-hand first. Gandalf got 10 of 27 tries right and the oracle baseline got all 27.

I don't give those nine a score of their own, because nine tests leave a lot to luck. A harness that passes 7 of them might really be a 45% harness that
got lucky, or a 94% one that had a bad day. Comparing two harnesses is just as hard. One has to pass at least 6 more tests than the other before I can rule
out luck, and that's the best case. With 9 tests, 6 is most of the benchmark. With 40, it's a gap of 15 points.

You can see every result, and what each run cost, on [the leaderboard as it stood on December 30, 2026](../moriabench/2026-12-30/). Today's Gandalf
is listed there as `gandalf-v1`.

## Teaching Gandalf to look things up

I'll fix search first. The next version of Gandalf will search by meaning instead of by exact phrase, and will look through my chats before telling me I
never said something. [MemBench](https://arxiv.org/abs/2506.21605) compared seven ways of remembering, using a small model (Qwen2.5-7B) and
multiple-choice questions. On its longest histories, the one built on retrieval got 83% right and the next best got 49%.

Better search can't help in the 35 tries where he never searched, so that version changes both things. I'll also count how often he searches, because
the score won't tell me which change helped. After that I'll try tagging the chats as well, in a version of its own, so I can see what the tags add.

Replacing old facts comes next. When I tell him something new, he needs to find the note it contradicts and change it.

## So how good is the benchmark?

Good enough to tell me that Gandalf can't find things. The oracle baseline gets 98% on Retrieve and he gets 27%, and that isn't luck.

It isn't good enough to choose between two versions of him that are close, when his own total moved by 7 tests from one run to another. There are still 12
tests that nothing has passed, 19 that you can pass by doing nothing, and a judge I've checked on 20 answers. It's also five weeks of one person's
chats, so it can't say how he'd do with yours.

The next Gandalf will test the benchmark as much as it tests him. If he starts finding what I said and his Retrieve score doesn't move, I'll be
back to reading failures.

Building something similar? Tell me on [LinkedIn](https://www.linkedin.com/in/krishna-raketla/).

## Sources

1. Epoch AI, [Benchmark Reviews](https://epoch.ai/benchmarks/reviews), checked December 2026.
2. OpenAI, [Why we no longer evaluate SWE-bench Verified](https://openai.com/index/why-we-no-longer-evaluate-swe-bench-verified/), 2026.
3. Zhu et al., [Establishing Best Practices for Building Rigorous Agentic Benchmarks](https://arxiv.org/abs/2507.02825), 2025.
4. Merrill et al., [Terminal-Bench: Benchmarking Agents on Hard, Realistic Tasks in Command Line Interfaces](https://arxiv.org/abs/2601.11868), 2026.
5. OpenAI and deepsense.ai, [Evaluate one plugin across model harnesses](https://developers.openai.com/cookbook/examples/partners/harness_aware_plugin_evals/harness_aware_plugin_evals.md), OpenAI Cookbook.
6. Froger et al., [ARE: Scaling Up Agent Environments and Evaluations](https://arxiv.org/abs/2509.17158), 2025. This is the paper on Gaia2.
7. Xiao et al., [AlpsBench: An LLM Personalization Benchmark for Real-Dialogue Memorization and Preference Alignment](https://arxiv.org/abs/2603.26680), 2026.
8. Tan et al., [MemBench: Towards More Comprehensive Evaluation on the Memory of LLM-based Agents](https://arxiv.org/abs/2506.21605), 2025.
