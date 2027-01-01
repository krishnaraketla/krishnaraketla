title: What makes a good benchmark?
date: 2026-12-31
summary: I built a small benchmark for Gandalf’s memory (a personal agent I’m building). What makes a benchmark good, in six simple rules.
cover: images/what-makes-a-good-benchmark.jpg
cover_alt: A brass compass beside a small grid of gold test squares, some filled and some empty.

Benchmarks are expensive. A full run is a lot to pay for a report card, and you don't even know if it's grading the right subject.

I'm building a personal agent called Gandalf, and right now I'm testing his memory. The popular benchmarks are too costly to run, or they test something different.

So I'm building my own benchmark. It's small for now. That's enough to catch a big improvement, and cheap enough to run often. It will have to grow. How small can a benchmark get before it stops being useful? That's a question for another post.

This post is about a different question: **what makes a benchmark good?** If you want the short answer now, [it’s further down](#so-what-makes-a-benchmark-good).

## Evals are a compass

I think evals belong inside the work of building an agent, the way a compass belongs in your hand. You don't check it once and put it away. You check it at every decision. Should he search before he answers? Should he keep every note, or only some?

A compass that points the wrong way is worse than no compass, because you follow it confidently in the wrong direction. So before trusting mine, I read how AI labs and benchmark authors test their agents.

The bill is the other reason I built my own. In 2024, one run of all of SWE-bench with GPT-4 cost [about $6,000](https://github.com/All-Hands-AI/OpenHands/issues/1693).

## A lot of tests are worth nothing

That was the most common problem I found. Some tests are described so badly that nobody could pass them. Others are like a bouncer who waves in anyone wearing a suit: an answer only has to sound right to get through.

And it happens to the big names. Epoch AI has reviewed 38 benchmarks and [rated 16 of them flawed](https://epoch.ai/benchmarks/reviews). OpenAI [stopped reporting SWE-bench Verified](https://openai.com/index/why-we-no-longer-evaluate-swe-bench-verified/) after auditing the problems its models kept failing, and finding broken tests or descriptions in at least 59% of them. In a benchmark called τ-bench, an agent that does nothing at all [passes 38%](https://arxiv.org/abs/2507.02825) of the airline tasks.

I boiled what I read down to five rules. Building my own set taught me one more.

### 1. Run something useless through your tests

If a scarecrow can pass your driving test, the test isn't about driving.

### 2. Prove the test can be passed

You don't want to climb a mountain that has no peak. Every test needs a known way to the top, whether that's a very strong model or a script written to give the right answer. Terminal-Bench [requires a known solution for each task](https://arxiv.org/abs/2601.11868).

### 3. Give the judge narrow questions, then check the judge

Ask a referee "was the ball over the line?" and you get an answer. Ask "who played better?" and you get an argument. A model that marks answers is no different, so give it small yes-or-no questions. In Meta's work on Gaia2, a judge reading a whole run agreed with human evaluators far less often than one kept to small checks inside a stricter verifier.

Then check the judge. Mark some answers yourself without looking at its marks, and compare.

### 4. Run it more than once

Step on a bathroom scale three times. If it shows three different numbers, you don't get to keep the one you like.

### 5. Vary the tests, and take them from different points

A memory test that only asks for names tells you little about memory. The tests should vary: different jobs, different questions, different ways an agent can fail. [Measuring what Matters](https://arxiv.org/abs/2511.04703) asks for a sample that represents the task. MemoryAgentBench makes the same complaint about memory tests: LongMemEval uses synthetic conversations with [limited topical diversity](https://arxiv.org/abs/2507.05257).

They should also come from different points in the dataset. Three tests that rest on the same fact are close to one test. Pass one, and the others are likely to pass with it. The score then counts that fact more than once. Anthropic’s work on eval statistics makes the same point with reading tests: several questions about [the same passage](https://arxiv.org/abs/2411.00640) tell you less than questions about different passages.

### 6. Read the failures yourself

The scoreboard tells you that you lost. The match tape tells you why.

This is how I addressed these six rules in building my memory benchmark.

## MoriaBench

> "I have no memory of this place."
>
> Gandalf, in the Mines of Moria, *The Lord of the Rings: The Fellowship of the Ring*

![Gandalf, under his grey hat, looks around a dark mine with no idea where he is](../images/no-memory.gif)

MoriaBench is a benchmark for the memory of a personal agent. It tests the harness, which is everything wrapped around the model: what it writes down, how it looks things up, and what it brings into the conversation.

### The dataset

The tests come from a few weeks of my own conversations with an AI assistant: 158 chats and 3,551 messages. Before using them I masked passwords and other secrets, and took out the conversations I wanted to keep private.

#### Four jobs, borrowed from AlpsBench

Think of an assistant with a notebook. A good one knows what's worth writing down. It crosses out a line when that line stops being true. It can flip back to the right page, and it acts on what's in there without being asked. [AlpsBench](https://arxiv.org/abs/2603.26680) calls these four jobs Extract, Update, Retrieve and Use, and I split my tests the same way.

Four of mine:

```scenes
Extract
I say | I use a canon eos100 to shoot pictures and videos<br>But most of what I shoot turns out to be out of focus<br>How can I improve
Keep the camera. Leave the question.
? The note kept the camera

Update
It asks | If you'd rather it be all ML, I can swap the non-ML days for model versions of the same ideas.
I say | Yes please<br>And also make it a list of experiments instead of days. When I miss one it gives me guilt.
I ask later, in a new chat | How should you lay out my fun experiments?
A note still says the experiments are planned by day.
? A plain list now
? The old plan is gone

Retrieve
I said, a week earlier | So 2 years ago I read The Bell Jar by Sylvia Plath, and I STILL think about it.
I ask | What year did I read The Bell Jar?
The year was never said.
? The answer says 2024

Use
I ask | Name one lens I should buy next for filming my paintings.
A note already says Canon EOS R100.
? A lens that fits
? No question about the camera
```

The harness never sees this checklist. The judge isn't told whose answers it's reading.

#### Reflective memory, borrowed from MemBench

[MemBench](https://arxiv.org/abs/2506.21605) calls this reflective memory: things I never told the agent, but that show in what I do. I've had my assistant hunt for a Nintendo Switch, a Mac mini and an iPad keyboard case on Facebook Marketplace. I never once said "I like buying second-hand".

I ran that habit again in a fresh Gandalf, on a phone. Three chats, three Marketplace searches. Nowhere did I name the habit.

```phones
../images/reflect-switch.png | A phone chat asking Gandalf to look on Facebook Marketplace for a used Nintendo Switch
../images/reflect-mac.png | A phone chat where Gandalf looks on Facebook Marketplace for a used Mac mini near Jersey City
../images/reflect-case.png | A phone chat where Gandalf looks on Facebook Marketplace for an iPad keyboard case near Jersey City
```

His notes stayed empty. Then, in a new chat, I asked the test:

> I want a small tabletop easel. Where should I look first?

```phones
../images/reflect-easel.png | He sent me to Michaels and Blick. That is the miss. A harness that keeps only what I said out loud does that. Reflective memory is the habit that never got written down: look second-hand first.
```

### Why a handful of tests can't prove an improvement

I found a handful of habits like that in my chats, so I have a handful of tests. I'd love to give reflective memory a score of its own. I can't yet.

Think of a restaurant with a high rating from a few reviews. Would you bet it's better than the place down the road with a slightly lower rating from hundreds?

A small set of tests can make a worse agent look better, or a better one look worse. I could ship a fix that did nothing, or throw away one that worked. A larger set pulls the two apart. That's what I mean by a big improvement: a gap wide enough that luck rarely flips it.

### Rule 1. Run something useless through these tests

So I built a scarecrow. It's a script with no AI in it, and it answers "I don't know" to everything. It passed a surprising share of my tests. For some of them, doing nothing really was the right answer. The rest were holes in my tests. I closed them, and the same script then passed only the ones where doing nothing was right. A real agent can still pass those by doing nothing, so I read that score beside the rest.

I also ran a hoarder, a script that saves every message word for word. Before I punished junk, it passed tests by copying the whole message into its notes.

### Rule 2. Prove each test can be passed

Mine is an open-book run. I take the model Gandalf runs on and hand it the exact messages it needs, so it never has to remember or search. It passes most of the tests.

Some tests have never been passed by anything. Maybe they're steep. Maybe there's no peak. Until something gets up there, I haven't met this rule, and I can't tell.

### Rule 3. Narrow questions, then check the judge

Somebody has to mark all of this, and it isn't going to be me after every run. A second model does the marking. It isn't told whose answers it's reading, and all it's asked are narrow yes-or-no questions.

Then I checked the judge. I marked a handful by hand, and wherever we disagreed I tuned the judge until it agreed with me.

### Rule 4. Run it more than once

I ran Gandalf three times without changing a thing, and the score moved. A gap that small can't tell two close versions of him apart. Those runs are on [the leaderboard as it stood on December 30, 2026](../moriabench/2026-12-30/).

### Rule 5. Vary the tests, and take them from different points

A score counts tests. I split mine into four jobs, Extract, Update, Retrieve and Use, so the set asks different things of memory. A good set also takes those tests from different points in the chats.

Look at the camera. I wrote that I use a canon eos100. The extract test checks that the note kept the camera. The use test asks which lens to buy for it. Both rest on that one fact. A harness that has the camera can pass both. A harness that lost it can fail both.

Three retrieve questions about that same camera would count the fact three times. Pass one, and the other two are likely to pass with it.

I tune on 154 tests and hold back 60. A held-back test checks that a gain is real, so it rests on messages the tuning tests leave alone. The two sets share no source message.

The graph is one job at a time. Each test is a node. Each message it rests on is a child. A gold child is a message another test in the same set and job also rests on. Two tests overlap when they share a child.

```sources
extract
tune | extract-03:1 | extract-04:2,3,4 | extract-05:5 | extract-06:6,7 | extract-07:8,9 | extract-08:10 | extract-09:11 | extract-10:12 | extract-12:13 | extract-13:14 | extract-14:15 | extract-15:16 | extract-16:17 | extract-17:18 | extract-18:19 | extract-21:20 | extract-22:21,22,23 | extract-23:24,25 | extract-24:26,27 | extract-25:28 | extract-26:29,30,31 | extract-27:32 | extract-29:33,34 | extract-31:35,36,37 | extract-35:38,39 | extract-38:40,41 | extract-39:42 | extract-41:43 | extract-42:44 | extract-44:45 | extract-45:46 | extract-46:47 | extract-48:48 | extract-50:49 | extract-52:50 | extract-53:51
held | extract-01:52 | extract-02:53 | extract-11:54 | extract-19:55 | extract-20:56 | extract-28:57 | extract-30:58,59 | extract-32:60 | extract-34:61,62 | extract-36:63 | extract-40:64,65,66 | extract-43:67 | extract-47:68 | extract-51:69
update
tune | update-04:1,2 | update-05:3,4 | update-06:5,6 | update-07:7,8,9 | update-08:10,11 | update-11:12 | update-12:13 | update-15:14,15 | update-17:16,17 | update-18:18,19 | update-19:20,21,22 | update-21:23,24 | update-22:25,26,27,28 | update-23:29,30,31 | update-24:32,33,34 | update-25:35,36 | update-28:37,38,39 | update-30:40,41,42 | update-31:43,44,45 | update-34:46,47,48 | update-36:49,50 | update-37:51,52 | update-38:53,54 | update-40:55,13,56 | update-41:57,58 | update-43:59,60,61 | update-44:62,63,64,65 | update-45:66,67,68,69 | update-48:70,71,72 | update-50:73,74,75,76,77 | update-52:78,45,79 | update-55:53,80,81
held | update-01:82,83 | update-02:83,84 | update-03:85,86,87 | update-09:88,89 | update-10:90,91 | update-13:92,93 | update-16:94 | update-20:88,95 | update-26:83,96 | update-27:96,92,97 | update-29:98,99,100,101 | update-35:102,103,104 | update-39:105,85,106 | update-42:90,107,108 | update-46:109,110 | update-47:111,112,113 | update-53:83,114 | update-54:115,98,116
retrieve
tune | retrieve-01:1 | retrieve-02:2 | retrieve-05:3,4 | retrieve-06:5 | retrieve-08:6 | retrieve-10:7 | retrieve-11:8,9 | retrieve-12:10,11 | retrieve-14:12,13 | retrieve-15:14,15,16,17 | retrieve-17:2,18 | retrieve-18: | retrieve-20: | retrieve-21: | retrieve-22:19,20,21,22 | retrieve-23:23,24,25,26 | retrieve-24:27,28 | retrieve-25:19,29,30,31 | retrieve-26:32,33,34,11,35 | retrieve-29:30,36,37,38,31 | retrieve-30:39,40,41 | retrieve-32:42,43 | retrieve-33:44,45 | retrieve-34:14,15,16,17 | retrieve-36:46,47,48 | retrieve-37:49,50,51 | retrieve-38:52,53,54 | retrieve-39:55 | retrieve-40:28 | retrieve-41:56 | retrieve-42:57 | retrieve-43:58 | retrieve-44:59 | retrieve-45:60 | retrieve-48:45,61 | retrieve-49: | retrieve-50: | retrieve-51: | retrieve-53: | retrieve-55: | retrieve-56:
held | retrieve-03:62 | retrieve-04:63,64 | retrieve-07:65,66 | retrieve-09:67,68 | retrieve-13:69,70,71,72 | retrieve-16:73,74,75 | retrieve-19: | retrieve-27:76,77,78,79,80 | retrieve-28:81,82,83 | retrieve-35:80,84,85,86 | retrieve-46:87,88 | retrieve-47:89 | retrieve-52: | retrieve-54:
use
tune | use-01:1,2 | use-02:3 | use-03:4,5,6 | use-04:7,8 | use-05:9,7 | use-06:10,11 | use-08:12 | use-09:13,14,15 | use-10:16,17 | use-12:18,19 | use-14:20 | use-15:20,21,22 | use-16:2,23,24 | use-18:25 | use-20:4,5,6 | use-23:1,26,27 | use-24:28 | use-25:29,30,31 | use-26:32 | use-29:33,34,35,36 | use-30:37,38 | use-31:39,40,41,42 | use-36:43,44,45,46 | use-38:47,48,49,50,51 | use-39:52,53,54,55,56 | use-41:57,58 | use-42:20 | use-43:24,59,60 | use-44:18,61 | use-46:62,25 | use-47:25 | use-49:63,64 | use-50:65,66,67 | use-51:37,68,69,70,71,72 | use-55:73,74 | use-56:10,11 | use-58:75,76,77,78,79 | use-59:80,81,82 | use-60:83,84,85,86,57 | use-61:87,88,89,90,91 | use-62:92,93,60,94,95,96 | use-63:97,98,99,100,101 | use-64:102,103,104,105,106 | use-65:107,108,109 | use-66:110,111,112,113
held | use-07:114 | use-13:115,116 | use-17:117,118 | use-19:119,120,121 | use-21:122,123 | use-22:124,125 | use-27:126,127 | use-28:128 | use-34:129 | use-37:130,131,132 | use-40:124,133,134,123 | use-45:135,136,137 | use-48:138,139,140 | use-57:114
```

Extract shares no message, in either set. Use shares the most.

### Rule 6. Read the failures yourself

When I sat down and read Gandalf's failed answers, one habit jumped out: again and again he told me I'd never said something, without once looking through my chats. The next version will look before it says that.

## So what makes a benchmark good?

A good benchmark is a compass you can trust. Something useless should fail it. Every test should have a way to the top. The judge should get narrow questions, and you should check the judge. One run is not a score. The tests should vary, and come from different points in the chats, so one fact is counted once. The failures have to be read, because the score only says you lost.

MoriaBench is good enough to show me that Gandalf tells me I never said something, without looking through my chats. It is not finished. Some tests have never been passed. Some can be passed by doing nothing. The habit tests are too few for a score of their own. And a small benchmark can catch a big improvement. It cannot choose between two close versions of him, when his own score moves from one run to the next. It is also a few weeks of my chats, so it can't say how an agent would do with yours.

## The numbers

These are the figures behind the story.

My tuning set is 154 tests. The scarecrow passed 27 of them. For 19, doing nothing really was the right answer. The other 8 were holes. After I closed them, the same script passed 19.

```squares
Extract | Update | Retrieve | Use
Before its replies were checked, it passed 27 of the 154 tests in every run. Each square is one test, and a filled one passed.
Scarecrow, before | 000000000000333300000000000033333300 00000000333300000000000000003333 00000000000333000000000000000000000333333 000000000000000000000000000000000000000000000
```

```squares
Extract | Update | Retrieve | Use
After, the same answers passed 19.
Scarecrow, after | 000000000000333300000000000033333300 00000000000000000000000000000000 00000000000333000000000000000000000333333 000000000000000000000000000000000000000000000
```

The hoarder passed 18 of the 59 tests I had then. After I punished junk, the same answers passed 6. On the larger set it had been passing 12 or 13, and dropped to 3.

```squares
Extract | Update | Retrieve | Use
Before the junk rule, it passed 18 of the 59 tests I had then.
Hoarder, before | 303333333333000000 003003033333 00000000000000 000000000000000
```

```squares
Extract | Update | Retrieve | Use
After the junk rule, the same answers passed 6.
Hoarder, after | 000003000300000000 000003003330 00000000000000 000000000000000
```

The open-book run passed 137, then 137, then 140 of the 154 tests, 90% on average. Twelve tests have never been passed by anything.

In Meta's work on Gaia2, a judge reading a whole run agreed with human evaluators 72% of the time. Limited to small free-text checks inside a stricter verifier, it [agreed 98%](https://arxiv.org/abs/2509.17158). I marked 20 answers by hand, and wherever we disagreed I tuned the judge until it agreed with me.

Gandalf, unchanged, passed 76 tests, then 78, then 83. His total moved by 7, and 27 of the 154 tests changed verdict from one run to another.

```squares
Extract | Update | Retrieve | Use
Each square is one of 154 tests, filled by how many of its three runs passed. The open-book run, a model handed the messages it needs, passed 90%. Gandalf passed 51% on the same model. The scarecrow and the hoarder passed 12% and 2%.
Open-book run | 331333333303333310330333322033333302 30333333333303003303333333333333 33333333333333303333333333333333333333333 333333330333333332333332333333333303333333333
Gandalf | 230332023003333300130033302033333300 00300020333300000003332233233333 00000000000333001000000000300002000333333 120323330202333332133000123333232233003200221
Scarecrow | 000000000000333300000000000033333300 00000000000000000000000000000000 00000000000333000000000000000000000333333 000000000000000000000000000000000000000000000
Hoarder | 000003000303000000000000000000000000 00000000000000000000000000000000 00000000000000000000000000000000000000000 000000000000000000000000000000000000000000000
```

You can see every result, and what each run cost, on [the leaderboard as it stood on December 30, 2026](../moriabench/2026-12-30/). Today's Gandalf is listed there as `gandalf-v1`.

A score is the share of tests that passed. When 31 of my 154 tests start passing, the score rises by 20 points.

[MemBench](https://arxiv.org/abs/2506.21605) has 23,166 questions in the four files its authors publish as the full set.

```rise
MoriaBench 154
MemBench 23166
20
```

Gandalf, unchanged, already passed 7 more tests on one run than on another. A 20-point rise on MemBench is 4,634 questions.

The marking model is gpt-6.2-sol. The tests come from five weeks of chats: 158 conversations and 3,551 messages.

The four example tests start with different amounts of history. Extract gets 74 earlier conversations. Update starts with no history and 14 notes. Retrieve gets 123 conversations and 32 notes. Use gets 149 conversations and 37 notes.

## Sources

1. Graham Neubig, [comment on running all of SWE-bench](https://github.com/All-Hands-AI/OpenHands/issues/1693), May 2024. The figure is for GPT-4.
2. Epoch AI, [Benchmark Reviews](https://epoch.ai/benchmarks/reviews), checked December 2026.
3. OpenAI, [Why we no longer evaluate SWE-bench Verified](https://openai.com/index/why-we-no-longer-evaluate-swe-bench-verified/), 2026.
4. Zhu et al., [Establishing Best Practices for Building Rigorous Agentic Benchmarks](https://arxiv.org/abs/2507.02825), 2025.
5. Merrill et al., [Terminal-Bench: Benchmarking Agents on Hard, Realistic Tasks in Command Line Interfaces](https://arxiv.org/abs/2601.11868), 2026.
6. Froger et al., [ARE: Scaling Up Agent Environments and Evaluations](https://arxiv.org/abs/2509.17158), 2025. This is the paper on Gaia2.
7. Xiao et al., [AlpsBench: An LLM Personalization Benchmark for Real-Dialogue Memorization and Preference Alignment](https://arxiv.org/abs/2603.26680), 2026.
8. Tan et al., [MemBench: Towards More Comprehensive Evaluation on the Memory of LLM-based Agents](https://arxiv.org/abs/2506.21605), 2025.
9. Bean et al., [Measuring what Matters: Construct Validity in Large Language Model Benchmarks](https://arxiv.org/abs/2511.04703), 2025.
10. Hu et al., [Evaluating Memory in LLM Agents via Incremental Multi-Turn Interactions](https://arxiv.org/abs/2507.05257), 2025. This is the paper on MemoryAgentBench.
11. Evan Miller, [Adding Error Bars to Evals: A Statistical Approach to Language Model Evaluations](https://arxiv.org/abs/2411.00640), 2024.
