# Choosing the copies to avoid failed comparisons

**Austin Quinn (primary author) · BJ Quinn (secondary contributor) · 14 December 2026**

The [main proof](README.md) permits a fixed schedule of copies. A more flexible choice gives a stronger guarantee when some rotations have different answers.

Fix the exact letter set and its anchor. Require rotation agreement as in the main proof at lengths 3 through 6. For longer lists, assume the comparisons through length 12 with at most six circular changes all hold, except possibly at **one** chosen length $k$, and there only on lists with **exactly six changes**. Comparisons with more than six changes are always unnecessary.

At length 12, as many as **145 failed rotation classes** on a given three-letter set, or **191 on a given four-letter set**, still cannot reduce the minimum excess on that set. A class counts once even if agreement fails on many different anchor masks.

## A more precise test

Compress each maximal run on the circle to one letter. The result for six changes is a circular sequence of six run letters. Group lists by this circular sequence, keeping the names of the letters. Let $d$ count its distinct rotations. For example, CGCGCG has two, CGTCGT has three and CGCGCT has six.

Use the column for $k$. The minimum excess is unchanged if, **for each run order separately**, the number of failed rotation classes is **strictly less** than the table entry.

| Distinct rotations $d$ | Length 7 | 8 | 9 | 10 | 11 | 12 |
|---:|---:|---:|---:|---:|---:|---:|
| 2 | 1 | 5 | 16 | 37 | 77 | 146 |
| 3 | 1 | 6 | 18 | 47 | 98 | 192 |
| 6 | 1 | 6 | 21 | 56 | 126 | 252 |

After removing the anchor on a three-letter set, a six-change run order must alternate between the two remaining letters. On a four-letter set there are two orders with $d=3$ and nine with $d=6$. This gives the simpler totals above, and the separate tests can allow more failures overall.

## Why routing works

Keep the downward paths and costs from the [main proof](README.md). For the upward part form a directed network. A node is a rotation class. It may send mass to a class one letter longer by duplicating a letter next to itself. The edge capacity is the number of **distinct spellings** of the shorter class for which duplicating the first letter gives that longer class. Thus total outgoing capacity equals the number of shorter spellings. Incoming capacity equals the number of longer spellings beginning with an equal pair, since deleting the first copy recovers a unique shorter spelling.

Send one unit per spelling at length six. A flow decomposes into paths by splitting in proportion to outgoing amounts, independently of the downward path once the length-six class is fixed. We only need paths passing through classes where rotation agreement holds.

To check that the original charge argument still applies, fix a binary circle at one of the longer lengths. At a prescribed pair of consecutive one slots, the edge can use exactly its capacity in distinct fillings, by rotation. Spread the edge mass uniformly over these fillings. For a fixed pair, the sets for different edges are disjoint because deleting one of the copies identifies the shorter class.

* If the zero holes select at least three positions, all fillings of the longer class pay. Their number bounds total incoming capacity.
* Otherwise take one witnessing step for each exceptional edge as in the main proof. The step specifies the location of the pair. All decisions on that step agree with the path. At most one unit is charged to each step of each filling, since its location and the two classes are determined. The number of eligible steps in that filling equals its excess.

Hence any flow of the required size proves the same lower bound. Duplication preserves the circular order of run letters. Different orders do not interact. Classes with fewer than six changes can follow the original schedule. For six changes we need to route only as far as the possibly failed level. Afterwards incoming mass at a node is at most its number of spellings, so the available outgoing capacity is sufficient at every remaining level.

## Why the flow survives

Fix one six-change run order. There is one node at length six, with $d$ spellings. Call the spelling of the six run letters starting at any particular run its **role**. The same role can occur at several runs. A longer class uses a role if it has a run of that role with length at least two.

At level $k$ connect every passing class to a sink by an edge of capacity $d$. The table counts the classes using any one specified role at this level. The count is the same for all roles. For example one can enumerate positive lengths for the six runs adding to $k$, retain lists with an enlarged run of the specified role, and take distinct circular words.

Suppose a cut separating the source from the sink costs less than $d$. No sink edge can cross it. Remove the forward edges crossing the cut. We show that all classes using some one role must still be reachable at level $k$.

Start with all roles available. Through each successive level maintain that every class using an available role is reachable. At length seven an unreachable class requires removal of the edge for its one enlarged role. In general take an unreachable class using $m>0$ currently available roles.

* If $m\ge2$, for each of these roles choose a run of that role of length at least two. Shorten it by one. The parent still uses another available role, so is reachable. To block all these parents takes capacity at least $m$. Indeed each choice gives a distinct spelling starting at the chosen run with an equal first pair. The run order read there identifies the role. This counts capacity correctly even if two choices give the same parent class.
* If $m=1$ at a level past seven, remove any extra copy that leaves the available role in use. There are at least two extra copies, so this is possible. The reachable parent again costs at least one unit to block.

For each such unreachable class withdraw its used available roles. Distinct child classes have disjoint incoming edges. Thus the number of roles withdrawn at a level is bounded by the removed capacity at that level. With total cut capacity less than $d$, at least one role remains. Every class using that role at the chosen level is reachable. They must all fail, since a passing class would reach the sink. The strict inequality in the test rules this out.

Every cut therefore has capacity at least $d$. The integral max-flow min-cut theorem gives the required $d$ units. The thresholds are sharp for this routing test. If every class using one specified role fails, the unit sent by enlarging that role first has nowhere to end. This does not show that a better forward rule exists at the threshold.

## Check

Run `python -I -B routes.py` from this directory. [The program](routes.py) enumerates every run order, computes edge capacities in both directions, checks the incoming-capacity inequality for every subset of available roles at every class, and counts the table entries. For each run order at length twelve it blocks all endpoints using a specified role and computes a flow of $d-1$. It then restores one such endpoint and checks a full flow of $d$. See [checks.txt](checks.txt).

OpenAI Codex contributed substantially to the mathematics, implementation, verification and writing. These are local checks. No independent review or priority is claimed.
