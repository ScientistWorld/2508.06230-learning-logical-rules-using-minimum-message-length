# Experiment Overview

All four experiments measure held-out balanced accuracy of the programs a
learner returns on hidden relational tasks, reported as mean paired
percentage-point differences against fixed comparator programs that ship with
the evaluator (so each number is an absolute accuracy shifted by a constant).

## data_efficiency (weight 0.3)

Can the learner generalise from very few labelled examples? Training sets of
1, 5, 10, 20 and 50 randomly drawn examples (a single example may be positive
or negative). The primary metric pools sizes 5-50; the size-1 result is
scored separately (it is the noisiest regime), and the second comparator
isolates whether a particular prior assumption about which rules are likely
helps at size 1.

## example_balance (weight 0.3)

Can the learner cope with skewed and one-class training sets? Twenty examples
with 20, 16, 12, 8, 4 or 0 positives. One-class sets are the hard case: a
rule set that labels everything (or nothing) positive fits them perfectly but
generalises at chance.

## standard_parity (weight 0.2, constraint)

Does the learner stay accurate when ordinary data (100 examples, natural class
balance) are available? This guards against methods that win the low-label
regimes by being systematically too general or too specific. The mean loss
of the five worst tasks bounds how much individual tasks may regress.

## noise_robustness (weight 0.2, constraint and headroom)

Does the learner stay accurate when 10-30% of training labels are random? This
is both a no-sacrifice check and a place where better noise handling can still
gain.
