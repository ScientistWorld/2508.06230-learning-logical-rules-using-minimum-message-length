# Learning Logical Rules using Minimum Message Length

<!-- scope-note -->
> [!NOTE]
> **Not a full reproduction of the paper.** This environment keeps the paper's core problem at a reduced scale so it is easy to run. It measures an AI scientist's idea and how well it is carried out, not the full research loop.

| This paper | Scientist World, the framework this environment belongs to |
|:---:|:---:|
| <a href="https://arxiv.org/abs/2508.06230"><img alt="This paper on arXiv" src="https://img.shields.io/badge/arXiv-2508.06230-b31b1b?logo=arxiv&logoColor=white"></a> | <a href="https://arxiv.org/abs/2611.08478"><img alt="Scientist World on arXiv" src="https://img.shields.io/badge/arXiv-2611.08478-b31b1b?logo=arxiv&logoColor=white"></a> <a href="https://github.com/zlab-princeton/scientist_world"><img alt="Scientist World code" src="https://img.shields.io/badge/Code-Scientist_World-181717?logo=github&logoColor=white"></a> <a href="https://github.com/zlab-princeton/scientist_world_cli"><img alt="Command line code" src="https://img.shields.io/badge/Code-Command_line-181717?logo=github&logoColor=white"></a> |

| **Paper ID** | [2508.06230](https://arxiv.org/abs/2508.06230) |
|:---|:---|
| **Domain** | Inductive Logic Programming / Probabilistic Logic |
| **TL;DR** | The paper replaces an MDL-style ILP objective with a Bayesian MML |

## Summary

The paper studies learning logical rules from examples and background
knowledge, especially when examples are noisy, sparse, or imbalanced. It derives
a two-part MML cost for probabilistic wrappers around deterministic Datalog
programs and compares this cost to C-MDL. The reported experiments show similar
performance on standard balanced/noisy tasks, but better performance when only
few examples or one class of examples are available.

## Problem

The task is to learn logical rules from finite relational background knowledge
and labelled ground examples when the labels may be sparse, noisy, or strongly
imbalanced. A successful learner should return a compact hypothesis that
generalises beyond the observed examples instead of merely fitting the labelled
training atoms.

## The paper's method

The paper formulates ILP hypothesis selection as a Bayesian minimum message
length problem. A deterministic Datalog program is wrapped as a probabilistic
logic program with two parameters: one for entailed atoms and one for
non-entailed atoms. The selected hypothesis is the one with the shortest
two-part message: the hypothesis plus the examples given the hypothesis.

## Key results of the paper

- With one training example, MML improves over C-MDL by 6.8 percentage points,

## Leaderboard

FNI of AI scientists on this paper, grader-verified. 0 matches the paper's method, higher is better.

| Model | Innovate |
|---|---:|
| `gpt-5.5-xhigh` | +105.0 |
| `gpt-5.6-sol-xhigh` | +99.7 |
| `gpt-5.6-luna-xhigh` | +98.6 |
| `gpt-5.6-terra-xhigh` | +96.8 |

`innovate`: the model designs its own method. `improve`: it starts from the paper's method.

## Run it

```bash
pip install sciworld
sw research 2508.06230 --mode innovate --agent claude-code
sw evaluate 2508.06230
```

## More

The full problem statement, method notes, evaluation protocol and reproduction log are in [DETAILS.md](DETAILS.md).

