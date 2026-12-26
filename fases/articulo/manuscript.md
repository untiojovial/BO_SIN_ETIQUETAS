---
title: "Which Bit Should an Optimizer Keep? Bayesian Optimization with Unlabeled Batch Feedback"
author: "Eduardo Pérez González"
date: "Draft of 26 December 2026. Not submitted, not peer reviewed."
lang: en
abstract: |
  A batch of evaluations can keep every response and still lose the link between responses and candidates. We ask what an optimizer should store about that link before the labels disappear. A recorder sees a uniformly random assignment of $m$ candidates to output slots and may store one of $L$ messages. It never sees the responses. Near a tie, the information about differences between candidates is a quadratic form. We determine its largest trace exactly for every $L$ when $m\le 6$, and for all but one interval of $L$ when $m=7$ or $8$. The best messages keep some candidates exactly and locate one more. With one bit per round, asking in turn whether each candidate fell in the first half of the slots gives the most information, on average, about the least informed contrast. We then test decisions in 51,200 simulated problems with four candidates and 24 rounds. Choosing the bit by its expected value lowers the final loss by 0.047 [0.040, 0.053] compared with that fixed rotation. Storing the full assignment in one round out of five uses the same number of bits and lowers it by 0.132 [0.125, 0.139]. That advantage disappears when 15 % of the stored bits are flipped. The adaptive bit must also tell the recorder which question was chosen, and that costs more than the bit itself. The 40-block test planned in advance missed its practical margin and a 400-block extension, also fixed in advance, met it. One deployed system does impose a hard limit on identity: Apple's advertising attribution returns two to four digits per response. In an emulation of that limit, giving each number to a single ad and taking turns performs like a full identifier, so the case does not call for an adaptive bit. No real system was measured, and this remains theory with simulations.
---

# 1. Introduction

Bayesian optimization (BO) chooses which candidates to evaluate next from a probabilistic model of an unknown objective. It assumes that each response comes back with the name of the candidate that produced it. Some pipelines lose that name. An archive may store the scores of a batch without the order, or an instrument may return several peaks without saying which sample caused each one.

If names can be stored, they should be stored. This paper studies what happens when only part of the link fits. A *recorder* sees the assignment of candidates to slots and writes a short message before any response is used. Which message helps the optimizer most?

**What we show.**

1. *An exact law for the information in a message* (Section 4). For $m$ candidates and $L$ messages we give the largest trace $T(L)$ of the local information about contrasts. The law is proved for every $L$ when $m\le 6$. It is attained by an explicit partition for every $m$ and $L$.
2. *Equal frequency does not make two bits equally useful* (Section 5). In a constructed example, one needs more than a million batches and the other 21.
3. *A test of choosing the bit from the data* (Section 6). The adaptive bit beats a fixed rotation. Storing complete assignments now and then beats both with the same number of bits, unless the channel is noisy.
4. *A deployed limit* (Section 7). Apple's advertising attribution returns at most four digits of identity per response. We work out what such a label can carry and emulate it.
5. *A result for the case with no message at all* (Appendix B). The rank of the batch menu limits how hard it can be to name the winner.

**What we do not claim.** Theorem 1 is close to a known inequality of @barnes2020, and the extremal sets behind Theorem 3 are known in the isoperimetry of the symmetric group [@ellis2017]. Local information is not loss: Theorem 3 optimizes the first and Section 6 measures the second. No real system was measured.

# 2. Related work

**Limited communication.** @barnes2020 bound the trace of the Fisher information in a $k$-bit message by $2^k$ times the largest variance of a projected score. They also write that trace as the energy of conditional means. Theorem 1 applies the same argument to a random permutation, where the variance can be computed and $2^k$ sharpens to $L-1$. @hanna2021 compress rewards in bandits. Here the reward arrives whole and the identity is compressed.

**Compression of permutations.** @wang2015 and @farnoud2016 study rate and distortion for permutations under ranking distances. We use squared Frobenius distance with centroids that need not be permutations. We did not find that case solved.

**Isoperimetry.** Cosets of smaller symmetric groups and initial segments of the lexicographic order are the conjectured or proved minimizers of the edge boundary in the transposition graph [@ellis2017]. The same families are optimal here for a different functional, a sum of centroid energies over a partition. The upper bound we use is of the linear programming type of @delsarte1973.

**Unknown group actions.** When a signal is seen through random group elements, the number of samples grows as a power of the noise fixed by the lowest invariant that separates two signals [@bandeira2023; @perry2017; @katsevich2023]. Changing the distribution of the group element can change that power [@abbe2017]. Appendix B relates the power to the rank of the batch menu.

**Missing correspondence.** Regression without correspondence goes back at least to broken random samples [@goel1975] and now has algebraic [@liang2023] and Gaussian process versions [@kohjima2025]. These works infer from given data. They do not choose batches or messages.

**Bandits and acquisition.** Anonymous feedback has been studied when rewards are summed [@pikeburke2018; @rejwan2019], and group testing has been used to pick sets of arms [@mukherjee2024]. Our lower bounds use the change of measure of @garivier2016. The knowledge gradient (KG), the expected improvement of the final recommendation after one more observation, follows @frazier2009.

The search behind this section was directed, not exhaustive. We make no claim of priority.

# 3. Model and notation

In each round the $m$ candidates of a batch are placed in $m$ slots by a uniformly random permutation matrix $P$, independent of the noise and of other rounds. The optimizer observes

$$Y=\delta P\theta+Z,\qquad Z\sim N(0,I_m),\qquad S\in\{1,\dots,L\},\quad S\sim Q(\cdot\mid P,\text{question}).$$

The question is chosen from past data before the round. The recorder reads $P$ and the question, never $Y$. Without $S$, a batch that contains all candidates says nothing about which one is best. If storage sorts the values, slots disappear and the message is worthless.

| Symbol | Meaning |
|:--|:----------|
| $m$, $L$ | candidates per batch, number of possible messages |
| $\theta$, $\delta$ | normalized means, signal to noise ratio |
| $P$, $S$ | placement (slot by candidate), message |
| $J$, $\Pi=I-J/m$ | all-ones matrix, projector on contrasts |
| $D_s=E[P\mid S=s]-J/m$ | what message $s$ reveals on average |
| $G=E[D_S^\top D_S]$ | local information about contrasts |
| $T(L)$ | largest trace of $G$ with $L$ messages |
| $\operatorname{fix}(g)$ | fixed points of the permutation $g$ |
| $S_k$, $\chi_\lambda$ | symmetric group on $k$ elements, irreducible character |
| KL, KG | Kullback–Leibler divergence, knowledge gradient |

Differentiating the mixture density at $\theta=0$ shows that $\delta^2v^\top Gv$ is the Fisher information in direction $v$. For two mean vectors $x,y$ with the same sum, the KL divergence of one round is $\tfrac{\delta^2}{2}(x-y)^\top G(x-y)+o(\delta^2)$. Over several rounds the conditional informations add, also for adaptive questions. All norms of matrices are Frobenius norms.

# 4. What a message can carry

## 4.1 A bound for any alphabet

**Lemma 1.** *If all rows and columns of $B$ sum to zero, then $E\langle B,P\rangle=0$ and $E\langle B,P\rangle^2=\|B\|^2/(m-1)$.*

*Proof.* Equal pairs of entries contribute $\|B\|^2/m$. For $i\ne i'$ and $j\ne j'$ the entries $P_{ij}$ and $P_{i'j'}$ are both one with probability $1/(m(m-1))$, and $\sum_{i'\ne i,j'\ne j}B_{i'j'}=B_{ij}$ because rows and columns sum to zero. This adds $\|B\|^2/(m(m-1))$. $\square$

**Theorem 1.** *Every recorder with at most $L$ messages has $\operatorname{tr}G\le (L-1)/(m-1)$.*

*Proof.* Let $p_s>0$ be the probability of message $s$. By Lemma 1 and Cauchy–Schwarz,
$$p_s\|D_s\|^2=E\big[(1\{S=s\}-p_s)\langle D_s,P\rangle\big]\le \sqrt{p_s(1-p_s)}\,\frac{\|D_s\|}{\sqrt{m-1}},$$
so $p_s\|D_s\|^2\le(1-p_s)/(m-1)$. Messages with $p_s=0$ contribute nothing. Sum over $s$. $\square$

**Theorem 2 (rotation).** *Let $2\le L\le m$. Split the slots into $L$ nonempty groups and, in round $t$, report the group that holds candidate $t \bmod m$. Over a complete cycle the average information is $\frac{L-1}{(m-1)^2}\Pi$. No design has a larger smallest eigenvalue on contrasts, on average.*

*Proof.* Given that candidate $i$ is in group $s$ of size $n_s$, it is uniform there and the others share the remaining positions equally. Hence $D_s=\frac{m}{m-1}a_su_i^\top$ with $u_i=e_i-\frac1m\mathbf 1$ and $a_s=\frac{1}{n_s}1_{\text{group }s}-\frac1m\mathbf 1$. Since $\sum_s\frac{n_s}{m}\|a_s\|^2=\frac{L-1}{m}$ and $\sum_iu_iu_i^\top=\Pi$, the average over $i$ is as stated. The smallest of $m-1$ eigenvalues is at most their mean, which Theorem 1 bounds. $\square$

The optimality is for complete cycles. After fewer than $m-1$ rounds some contrast has received no information (Figure 1a).

## 4.2 The exact law

Randomized recorders reduce to partitions of the $m!$ placements into $L$ cells, because revealing the recorder's own randomness only adds information. For a partition into cells $C$,

$$\operatorname{tr}G=\frac1{m!}\sum_C\frac{1}{|C|}\Big\|\sum_{P\in C}P\Big\|^2-1 .\qquad\qquad(1)$$

For $2\le k\le m$ define the line
$$\ell_k(L)=m-k-\frac1{k-1}+\frac{k!}{(k-1)\,m!}\,L ,$$
which passes through the points $\big(\tfrac{m!}{k!},\,m-k\big)$ and $\big(\tfrac{m!}{(k-1)!},\,m-k+1\big)$.

**Theorem 3.** *Let $m\ge3$ and $m!/k!\le L\le m!/(k-1)!$.*

(a) *$T(L)\ge\ell_k(L)$ for every such $m,k,L$.*

(b) *$T(L)=\ell_k(L)$ when $k\in\{2,3,m\}$, for every $m$.*

(c) *$T(L)=\ell_k(L)$ for every $k$ when $m\le6$, and for every $k\ne5$ when $m\in\{7,8\}$. For $k=5$ the excess over $\ell_5$ is at most 0.056 if $m=7$ and 0.059 if $m=8$.*

*Proof of (a).* Group the placements by the candidates in the first $m-k$ slots. This gives $m!/k!$ cells, each a coset of $S_k$. The centroid of a cell has squared norm $(m-k)+1$, so the trace is $m-k$. Now split one cell into $j\le k$ parts according to where a reference candidate sits among the last $k$ slots, in $j$ groups. By the computation in Theorem 2 applied inside the cell, its contribution grows by $\frac{k!}{m!}\cdot\frac{j-1}{k-1}$. Every extra message therefore adds the same amount, up to $k$ parts per cell. $\square$

*Proof of (b) and (c).* Put
$$\varphi_k(g)=m-k+1-\frac1{k-1}-\operatorname{fix}(g)+\frac{k!}{k-1}1\{g=\mathrm{id}\}.$$
Suppose that $\psi=\sum_\lambda c_\lambda\chi_\lambda$ has $c_\lambda\ge0$ and $\psi\le\varphi_k$ on every conjugacy class. Characters are positive definite, so for every cell
$$0\le\sum_{P,Q\in C}\psi(P^{-1}Q)\le\sum_{P,Q\in C}\varphi_k(P^{-1}Q).$$
Since $\langle P,Q\rangle=\operatorname{fix}(P^{-1}Q)$, this says $\frac1{|C|}\|\sum_{P\in C}P\|^2\le\big(m-k+1-\frac1{k-1}\big)|C|+\frac{k!}{k-1}$. Adding over $L$ cells in (1) gives $T(L)\le\ell_k(L)$, for all $L$. It remains to exhibit $\psi$.

- $k=2$: $\varphi_2\ge0$ everywhere, so $\psi=0$ works.
- $k=3$: $\psi=\frac12\operatorname{sgn}$. At the identity both sides are $\frac12$, at a transposition both are $-\frac12$, and otherwise $\varphi_3\ge\frac12$.
- $k=m$: $\varphi_m=\frac{1}{m-1}\chi_{\mathrm{reg}}-\chi_{(m-1,1)}-\frac1{m-1}$. The coefficients of the trivial and standard characters vanish and the rest are positive, so $\psi=\varphi_m$. This is another proof of Theorem 1 for partitions.
- $m=5,\ k=4$: $\psi=\frac13\big(2\chi_{(2,2,1)}+\chi_{(2,1,1,1)}\big)$. Table 1 checks every class.
- Remaining cases: rational coefficients found by linear programming and verified with exact arithmetic (Section 9). For $m=6$, $k=4$ and $5$, the functions are $\frac13(\chi_{(2,2,2)}+\chi_{(2,2,1,1)})$ and $\frac14\big(\chi_{(3,3)}+4\chi_{(3,2,1)}+2\chi_{(3,1,1,1)}+\chi_{(2,2,1,1)}+\chi_{(2,1,1,1,1)}\big)$. $\square$

Table: **Table 1.** Certificate for five candidates and $5\le L\le20$.

| class | id | (2) | (2,2) | (3) | (3,2) | (4) | (5) |
|:--|--:|--:|--:|--:|--:|--:|--:|
| fixed points | 5 | 3 | 1 | 2 | 0 | 1 | 0 |
| $\varphi_4$ | 14/3 | −4/3 | 2/3 | −1/3 | 5/3 | 2/3 | 5/3 |
| $\psi$ | 14/3 | −4/3 | 2/3 | −1/3 | −1/3 | 2/3 | −1/3 |

For five candidates this gives $T(L)=1+(L-5)/15$ when $5\le L\le20$, an interval that an earlier version of this project had left open (Figure 1b). For $m\ge9$ and intermediate $k$ the question is open. For $m=7$ and $k=5$ an annealing search over cells reached the value that $\ell_5$ requires in 55 of 60 starts and never exceeded it, which suggests that the law also holds there. Exploratory linear programs up to $m=11$ show intervals where this type of bound does not reach $\ell_k$, so either the bound or the construction must change there.

![**Figure 1.** (a) Eigenvalues of the average information for five candidates. A fixed reference puts everything in one contrast; the rotation spreads the same trace over all four. (b) The law of Theorem 3 for five candidates. The shaded area is the gap between the bounds known before.](figuras/fig1_information.png)

## 4.3 Spending a budget of bits

With public random renaming, the average information is $\frac{T(L)}{m-1}\Pi$. For four candidates a message of $b$ bits carries the following fraction of a full label.

| bits $b$ | 1 | 2 | 3 | 4 | 5 |
|:--|--:|--:|--:|--:|--:|
| messages | 2 | 4 | 8 | 16 | 24 |
| $T/3$ | 1/9 | 1/3 | 1/2 | 7/9 | 1 |
| per bit | 0.111 | 0.167 | 0.167 | 0.194 | 0.200 |

With 24 bits and at least five rounds, dynamic programming gives 43/9 (four full labels and one 4-bit message). One bit in each of 24 rounds gives 24/9. Writing five placements together as one number needs 23 bits, because $24^5<2^{23}$, and with the remaining bit reaches 46/9. That code must hold five placements in memory until the message is written.

**Proposition 1.** *Let $m=4$, let a reading cost 1 and a stored bit cost $\lambda\ge0$. Among the messages in the table, the full label maximizes local information per unit cost for every $\lambda$.*

*Proof.* With $t_b=T/3$ we need $t_b(4+5\lambda)\le 4+b\lambda$. This holds because $t_b\le1$ and $5t_b\le b$ in every column. $\square$

So a single bit per round is not a cheap way to save bits. It is the right unit only when each round has a hard limit. The proposition covers messages written round by round. If many rounds are compressed jointly, the limit is the mutual information between message and placement. A numerical search then finds a randomized message worth 0.229 per bit, against 0.218 for the full label. We have not proved that it is the best one.

# 5. Two bits with the same frequency

Suppose only two mean vectors remain possible, $x$ and $y$, which differ by exchanging the means of candidates $i$ and $j$.

**Theorem 4 (directed bit).** *Among balanced one-bit messages, "does $i$ come before $j$?" maximizes the first-order KL divergence. If $x-y=a(e_i-e_j)$, the energy $\|E[S\,P(x-y)]\|^2$ with $S=\pm1$ equals $\frac{4a^2(m+1)}{3m(m-1)}$.*

The proof is in Appendix A. For $3\le m\le12$ an exact enumeration shows that no unbalanced bit does better. We conjecture the same for all $m$.

The parity of the placement is also a balanced bit. It is almost useless.

**Example 1.** Let $m=4$, $x=(1,\frac13,-\frac13,-1)$, $y$ the vector with the extremes exchanged, $\delta=\frac12$ and error at most 5 % under each hypothesis. With parity, any fixed number of batches that suffices is at least **1,055,839**. With relative order, **21** batches suffice.

Under parity all moments of the two laws agree below degree $m(m-1)/2=6$, because the first alternating polynomial is the Vandermonde product. The squared distance between the laws is $\frac{4}{m!}\det\big[e^{\delta^2x_ix_j}\big]\approx3.80\times10^{-6}$, of order $\delta^{12}$ (Figure 2). Appendix A gives the certificates. The first number is a valid lower bound and a loose one: with the KL divergence computed numerically it rises to 3,263,642. The second is close to tight for this bit, since the likelihood ratio test still errs 5.16 % of the time with 20 batches in simulation. The example is built to separate the two bits and says nothing about how common such cases are.

![**Figure 2.** Squared distance between the two hypotheses of Example 1 per batch, relative to the standard normal density. The slopes at small $\delta$ match the orders written on the curves.](figuras/fig2_first_signal.png)

# 6. Do better messages give better decisions?

## 6.1 Policies

The posterior is a mixture over placements. With a finite prior it is a table of weights. With a Gaussian process (GP) prior each placement history is one Gaussian component, and all components share a covariance. The KG of a question sums exactly over messages and averages over 64 simulated batches. No closed-form Gaussian acquisition is used, because a mixture is not Gaussian.

All policies take 96 readings in 24 rounds of one batch with four candidates.

| Policy | Rule | Message bits | Bits to announce the question |
|:-----|:----------|---:|---:|
| rotation | is candidate $t \bmod 4$ in the first half? | 24 | 0 |
| adaptive bit | best of ten binary questions by KG | 24 | 96 |
| cyclic pairs, random bit | relative order of six pairs in turn; random balanced bit | 24 | 0 |
| 4 full + 4 bits | full labels in rounds 1, 6, 11, 16; rotation in 21–24 | 24 | 0 |
| 4 full + 16 symbols | same, with one 16-symbol message in round 24 | 24 | 0 |
| occasional full labels | full label in one round of five, random phase | 24 on average | 0 |
| adaptive budget | best KG per bit among 21 questions of 1 to 5 bits | at most 24 | up to 120 |
| joint code | five full labels in one 23-bit number, plus one bit | 24 | 0 |
| full labels | always | 120 | 0 |

## 6.2 Protocol fixed in advance

The protocol and the code were committed before any new seed was used (commit `7219b83`). It is a local record, not an external preregistration, and its author had seen an earlier study with the same design. The population is the 24 permutations of $(1,\frac13,-\frac13,-1)$ with $\delta=\frac12$. The primary contrast is the adaptive bit minus the rotation in final simple loss, the value of the best candidate minus the value of the recommended one. Blocks have 128 problems. Intervals are 95 % percentile intervals from 20,000 resamples of whole blocks.

We call an improvement practical if the whole interval is below $-0.02$. The protocol valued that margin at two and a half rounds of rotation, from the earlier study. In the new data it is worth two. The original plan had 40 blocks. The earlier effect and standard error gave it about 26 % power, so we also fixed a 400-block extension with other seeds to decide the claim.

## 6.3 Results

**Primary contrast.** With 40 blocks the difference is −0.0413 with 95 % interval [−0.0660, −0.0173]. The upper limit is above $-0.02$, so **the original criterion was not met**. With 400 blocks it is −0.0466 with 95 % interval [−0.0535, −0.0396], which meets it. The error of identification falls by 0.032 [0.026, 0.038]. The two runs agree in size. They differ in precision.

**Other ways to spend 24 bits.** The full ranking is in Table 2.

| Policy | message bits | final loss, 95 % interval | best found |
|:---|--:|:----|--:|
| full labels, always | 120.0 | 0.0876 [0.0856, 0.0897] | 87.5 % |
| joint code, 5 rounds | 24.0 | 0.3279 [0.3236, 0.3320] | 63.7 % |
| adaptive budget | 23.5 | 0.3297 [0.3253, 0.3341] | 64.0 % |
| occasional full labels | 24.0 | 0.3405 [0.3358, 0.3450] | 62.6 % |
| 4 full + 16 symbols | 24.0 | 0.3412 [0.3367, 0.3458] | 62.8 % |
| 4 full + 4 bits | 24.0 | 0.3542 [0.3498, 0.3585] | 61.9 % |
| adaptive bit (KG) | 24.0 | 0.4260 [0.4210, 0.4311] | 57.1 % |
| rotation | 24.0 | 0.4726 [0.4673, 0.4780] | 53.9 % |
| cyclic pairs | 24.0 | 0.5109 [0.5053, 0.5164] | 51.2 % |
| random bit | 24.0 | 0.6576 [0.6515, 0.6637] | 42.2 % |
| no message | 0.0 | 0.9984 [0.9921, 1.0047] | 24.9 % |

Table: **Table 2.** Final results of the 400-block study.

All six secondary contrasts had the predicted sign, with Holm-adjusted $p$ below 0.001. In order of size:

| Contrast | difference, 95 % interval |
|:-----|:---|
| occasional full labels − rotation | −0.1321 [−0.1393, −0.1250] |
| adaptive bit (KG) − 4 full + 4 bits | 0.0718 [0.0656, 0.0781] |
| adaptive bit (KG) − rotation (error rate) | −0.0320 [−0.0377, −0.0262] |
| joint code, 5 rounds − 4 full + 16 symbols | −0.0134 [−0.0174, −0.0093] |
| 4 full + 16 symbols − 4 full + 4 bits | −0.0130 [−0.0169, −0.0090] |
| adaptive budget − 4 full + 16 symbols | −0.0116 [−0.0177, −0.0055] |

The adaptive bit beats the rotation, but every policy that saves its bits for complete labels beats the adaptive bit. With at most 24 message bits the joint code and the adaptive budget come first, and they are tied: −0.0018 with 95 % interval [−0.0077, 0.0040]. Occasional labels and the 16-symbol message are tied as well: −0.0008 with 95 % interval [−0.0064, 0.0049]. These two comparisons were not planned. Occasional labels beat the adaptive bit by 0.086 [0.079, 0.092], also outside the registered list. When the question does not depend on the data, the ranking follows the local information of Section 4.3: 24/9 for the rotation, 40/9 for four labels and four bits, 43/9 with the 16-symbol message, 46/9 for the joint code.

**Cost of asking.** Choosing among ten questions takes 4 bits in fixed length, four times the message. If that link has the same price as storage, the adaptive bit loses to the rotation from a price of half a reading per bit (Figure 3b). In that accounting the adaptive bit uses 5 bits per round, exactly what a full label needs.

**Cheap labels.** At a fixed total cost, always storing full labels is best at every price we tried, from 0 to 16 readings per bit, as Proposition 1 suggests.

![**Figure 3.** Reference setting. (a) Mean loss by round, with 95 % bands. (b) Mean loss when each policy spends 96 units, a reading costs 1 and the price of a stored bit varies; colors as in (a). (c) Final loss, message bits and bits needed to announce the questions. Intervals are narrower than the markers.](figuras/fig3_loss_cost.png)

**Robustness.** Figure 4 repeats the contrasts with 40 blocks per condition. These results are exploratory.

- The adaptive bit keeps an advantage of about 0.04 to 0.05 over the rotation from $\delta=0.25$ to $1$, with bit errors, and when the set of values is unknown. At $\delta=2$ both policies are nearly perfect and equivalent within the margin.
- Occasional full labels lose their advantage in a noisy channel. With 15 % of bits flipped, a 5-bit label arrives intact 44 % of the time. If the decoder knows the error rate the difference from the rotation is −0.006 [−0.033, 0.022]. If it ignores it, the difference is 0.030 [0.005, 0.056], in favor of the rotation.
- Ignoring a 15 % error rate costs full labels 0.051 [0.041, 0.061] of loss and has no detectable cost for one-bit messages.

![**Figure 4.** Difference from the rotation in each condition. Points to the left of the dashed line beat the rotation by more than the margin.](figuras/fig4_robustness.png)

## 6.4 Beyond the finite prior

**GP prior.** Twelve points in the unit square, a Matérn 5/2 kernel, six allowed batches of four, 12 rounds and 320 random functions. The policy chooses batch and question together. Choosing the batch matters: −0.104 with 95 % interval [−0.177, −0.034] against random batches, both with a rotating bit. Choosing the question on top of the batch gives −0.057 with 95 % interval [−0.120, 0.009], which is **inconclusive**. Occasional full labels at nearly the same cost give −0.081 with 95 % interval [−0.134, −0.031].

**Frozen test functions.** On eight standard two-dimensional functions with 40 noise replicates each, the joint choice has lower mean loss than the best batch with a rotating bit in 4 of 8, and occasional labels in 6 of 8. On six-hump camel and Ackley the policy with no message was at least as good as the rotating bit. We draw no general conclusion from eight functions.

**Approximation.** The GP runs use 32 particles, reduced with the resampling rule of @fearnhead2003. Against the exact mixture after three rounds with one bit (1,728 components), the largest error in the posterior mean over candidates averages 0.11 prior standard deviations with 32 particles, which pick the same candidate 82 % of the time. The exact value lost by that is 0.010. With 512 particles agreement is 98 %. Rank tests found no miscalibration in any of the eight cases (smallest $p$ 0.12). A decision over 60 options takes 16 ms with 32 particles and 249 ms with 512.

**An exercise with stored planner results.** We took a stored results table of AxisForge, a robot grasp planner, with four search orders evaluated by its exact simulator on scanned objects. No physical trial is involved. Twenty product families fixed the noise scale. Sixty others formed ten disjoint groups, which are the independent units of a $t$ interval. In each round the four planners process one object and a second process shuffles their scores. The adaptive bit minus the rotation is −0.019 with 95 % interval [−0.097, 0.058] (**inconclusive**), and occasional labels minus the rotation −0.100 with 95 % interval [−0.188, −0.012]. Storing the names costs 5 bits per round. Recomputing one batch costs about 2.1 seconds. In this system the names should simply be stored.

# 7. A deployed limit on identity

## 7.1 Two digits per response

An advertising network shows many ads and wants to know which one brings most installations. On iOS the installation is reported in a *postback* that does not name the ad. It carries a number that the network chose before showing the ad. In versions 1 to 3 of SKAdNetwork the number is an integer from 1 to 100 [@applecampaign2026]. In version 4 and in AdAttributionKit it has up to four digits, and the operating system decides, from the size of the crowd, whether two, three or four of them arrive [@applesource2026; @applewindows2026]. Postbacks from small crowds carry two digits, and so do all second and third postbacks. The label is therefore fixed before the outcome, may hold no more than 100 values (6.6 bits), and cannot be enlarged by the network. The network does choose which ads share a number, and it can change that table from one round to the next.

This is a hard limit on identity in a deployed system. It differs from Section 4 in one respect that matters: each response carries its own label, while there one message describes a whole batch.

## 7.2 What a label per response can carry

**Proposition 2.** *In each round a public table gives one of $K$ labels to each of $m$ candidates, every label is used, and the label of every slot is reported. Then $G=\sum_s\frac1{n_s}1_s1_s^\top-\frac Jm$, with $1_s$ the indicator of the $n_s$ candidates labeled $s$. This is the projector onto the contrasts between labels, and its trace is $K-1$. Over $T$ rounds the smallest eigenvalue of the average on contrasts is at most $\frac{K-1}{m-1}$, and it is zero if $T<\frac{m-1}{K-1}$. If $m=K^2$ with $K$ prime, the $K+1$ parallel classes of the affine plane reach both limits.*

*Proof.* Given the labels, a candidate is uniform over the slots that show its label. Two candidates with the same label have centroid columns with inner product $\frac1{n_s}-\frac1m$, and two with different labels $-\frac1m$, whatever the message. This is the stated projector, of rank $K-1$. The sum of $T$ of them has rank at most $T(K-1)$, and the smallest of $m-1$ eigenvalues is at most their mean. In the affine plane each pair of candidates shares a label in exactly one of the $K+1$ classes, so all off-diagonal entries of the average agree. $\square$

With a fixed table, $m-K$ contrasts are never seen. With 100 labels, 1,000 ads need at least 11 tables and 10,000 ads need 101. The construction is a classical resolvable design, and $K+1$ classes are the equality case of an inequality of Bose [see @khan2008]. We claim nothing new in it.

The network also decides how often each ad is shown, and that matters more than the table.

**Proposition 3.** *Let candidate $i$ receive $n_i\ge0$ expected responses at rate one, with $\sum_in_i=N$. Suppose that only the total of each label is seen, a Poisson count, and that all rates share an unknown factor. When all rates equal one, the information about their differences has trace at most $N(1-\frac1K)$. Equality holds only when each label shows a single candidate and the $n_i$ of those $K$ candidates are equal. Showing all $m$ candidates equally, in equal groups, keeps the fraction $K/m$ of that maximum.*

*Proof.* Let $N_s$ be the sum of $n_i$ in label $s$, $p_s=N_s/N$ and $c_s=\sum_{i\in s}(n_i/N_s)^2\le1$. Removing the common factor from the information matrix leaves trace $\sum_s\sum_{i\in s}\frac{n_i^2}{N_s}-\sum_i\frac{n_i^2}{N}=N\sum_sp_s(1-p_s)c_s\le N\sum_sp_s(1-p_s)\le N(1-\frac1K)$. In equal groups $c_s=K/m$. $\square$

So a network that may choose what is on the air should give each number to one ad and take turns.

## 7.3 An emulation

We simulated 121 ads with 11 labels and 22 rounds of 550 expected conversions. Ad rates are Gamma with a coefficient of variation of 30 %, and the decoder is Bayesian. Loss is the fraction of the best rate that is given up. Protocol and code were committed before the runs (commit `dda97d3`), but their author had seen pilot runs with other seeds and knew the direction of most contrasts. No advertising account was measured.

| Ads on the air | Labels | loss, 95 % interval | best found |
|:----|:------|:----|--:|
| all | fixed groups | 0.4144 [0.4085, 0.4202] | 2.2 % |
| all | rotating groups (affine plane) | 0.1452 [0.1405, 0.1500] | 26.6 % |
| all | ten ads alone, chosen by the model; the rest share one label | 0.0805 [0.0770, 0.0839] | 39.9 % |
| 11, always the same | one per ad | 0.2156 [0.2115, 0.2197] | 8.7 % |
| 11, in turns | one per ad | 0.0246 [0.0230, 0.0263] | 64.2 % |
| 11, Thompson sampling | one per ad | 0.0158 [0.0144, 0.0173] | 74.7 % |
| all | full identifier, no limit | 0.0257 [0.0242, 0.0272] | 62.8 % |

Table: **Table 3.** Emulation of a limit of 11 labels per response, 100 blocks of 32 problems.

The primary contrast, single ads in turns minus rotating groups, is −0.1206 with 95 % interval [−0.1254, −0.1158]. Turns are equivalent within the margin to a full identifier, −0.0011 with 95 % interval [−0.0033, 0.0011], as they should be, because in this model both give every ad the same expected count under its own label. If every ad must stay on the air, changing the table is worth 0.269 [0.262, 0.276] over a fixed one, and isolating the ads that look best is worth a further 0.065 [0.059, 0.070]. Both remain far from turns.

Nine exploratory settings used 16 to 40 blocks each. Turns had a lower loss than rotating groups in all of them (Figure 5).

- When demand changes from round to round by an unknown factor, turns lose 0.010 [0.006, 0.014] to a full identifier, less than the margin.
- When a quarter of the conversions arrive late, under the previous table, turns still beat rotating groups by 0.164 [0.155, 0.175].
- Choosing the ads by Thompson sampling helps when conversions are scarce, −0.049 with 95 % interval [−0.061, −0.039], and hurts when ads differ a lot, 0.031 with 95 % interval [0.022, 0.041] at a variation of 200 %, because the best ad is sometimes never tried.
- With 97 labels, 9,409 ads and 12 rounds, turns reach only 1,164 ads and still have the lowest loss of the fixed schedules. They beat even the full identifier spread over all ads, −0.027 with 95 % interval [−0.040, −0.014]. That is an effect of concentrating conversions, not of the labels.

![**Figure 5.** Emulated limit per response. (a) Loss in the reference setting; intervals are narrower than the markers. (b) Loss of three schedules that do not look at the data, by setting, with 95 % intervals.](figuras/fig5_labels.png)

**What the case teaches.** The limit exists, but it does not make the adaptive bit of Section 6 practical. If the experimenter controls exposure, one ad per number costs nothing measurable in this model. If not, the table should rotate or adapt, which is a question about groups of candidates and not about one bit per batch. The emulation ignores that the number of digits depends on crowd size and on the identifier itself.

# 8. Null results and limitations

- The 40-block criterion fixed in the original plan was not met, twice: in the earlier study and here.
- The adaptive question was inconclusive under the GP prior and in the AxisForge exercise.
- Fisher information at a tie is not loss. The agreement between both rankings in Section 6.3 is an observation in one population.
- The main population knows the set of values. Section 6.3 includes one alternative, with three shapes and three scales.
- Theorem 3 is open for $m\ge9$ with intermediate $k$, and for $k=5$ when $m=7,8$. Theorem 4 is a conjecture for unbalanced bits when $m>12$.
- Placements are assumed uniform and exogenous. A recorder that can choose the order, or see the values, breaks Theorem 1.
- The deployed limit of Section 7 applies to each response. We still have no example of a recorder limited in bits per batch, which is the setting of Sections 4 to 6. Finding one, and measuring its bit error rate, would decide whether the one-bit problem is practical.
- Section 7 emulates a published rule. It uses no data from any network, and its decoder knows the distribution of the rates.
- Implementation costs on a real recorder were not measured, only counted in bits, seconds and memory of our code.

**What would change the conclusion.** A noisy channel between the recorder and the archive favors short messages. A per-round limit below $\lceil\log_2 m!\rceil$ bits rules out full labels. Without either, store the names.

# 9. Reproducibility and instructions for reviewers

`bash fases/reproducir.sh` creates an environment, reruns the original checks, the independent audits, the component tests, every study and the figures, and rebuilds this document from the stored numbers. Simulation results are filled in from the results files when this document is built. The exact constants of Sections 4, 5 and 7 and the appendices are typed, and the build stops if any of them disagrees with the audit files. The whole run takes about twelve minutes on four cores.

Suggested order of attack:

1. *Theorem 3.* Check Table 1 by hand, then run `fases/fase2/e_tramos.py`. It re-derives characters, verifies every certificate with rational arithmetic and compares the law with all 203 partitions for $m=3$ and all $2^{24}$ cells for $m=4$. A search for five candidates never exceeded it.
2. *Novelty.* If you know Theorem 3 as a result on quantization in association schemes, that is the most useful thing you can tell us.
3. *Blindness.* The recorder in `fases/fase4/sinetiquetas/lab.py` has no argument for readings. The truth can live in another process, and the tests check that the policy side never holds it. The large studies use a faster engine in a single process, which the tests compare with this component.
4. *Analysis plans.* Compare `fases/fase5/PREREGISTRO.md` at commit `7219b83` with Section 6, and `fases/fase6/PREREGISTRO.md` at commit `dda97d3` with Section 7. `fases/auditoria_final.py` recomputes the contrasts from the raw blocks with a second method.
5. *Example 1.* `fases/fase2/f_certificados.py` computes both certificates with interval arithmetic and without the original code.

**Disclosure.** Code, audits and drafting were done with an AI coding assistant (Claude Code). The author should check every proof before submission.

# Appendix A. Proofs for Section 5

**Theorem 4.** Let $W=P(x-y)=a(e_p-e_q)$, where $(p,q)$ are the slots of $i$ and $j$, uniform over ordered pairs. For a unit vector $v$, $v^\top E[SW]\le E|v^\top W|$. Order the entries of $v$ as $v_{(1)}\ge\dots\ge v_{(m)}$ and put $t_k=m+1-2k$. Then $E|v^\top W|=\frac{2a}{m(m-1)}\sum_kt_kv_{(k)}\le\frac{2a}{m(m-1)}\|t\|$, and $\|t\|^2=m(m^2-1)/3$. Squaring gives the bound. Equality holds for $v\propto t$ and $S=\operatorname{sgn}(v^\top W)$, that is, the relative order of the two slots. This bit is balanced because exchanging $i$ and $j$ flips it. $\square$

*Unbalanced bits.* If the bit is 1 on a set $A$ of $k$ ordered slot pairs out of $M=m(m-1)$, the energy is $a^2\|s\|^2/(k(M-k))$, with $s$ the outdegree minus the indegree of $A$. For fixed $k$ an optimal $A$ is a staircase, and there are as many staircases as the $m$-th Catalan number. We enumerated all of them with exact fractions for $3\le m\le12$.

**Parity certificate.** Write $p_\pm$ for the densities given the parity. Their difference relative to the standard normal density is $\frac{2}{m!}\sum_P\operatorname{sgn}(P)\,e^{\delta z^\top Px-\delta^2\|x\|^2/2}$. Squaring, integrating and applying Leibniz' formula gives $D=\frac4{m!}\det[e^{\delta^2x_ix_j}]$. For $m\ge3$ each parity class is transitive on slots, so by Jensen each density is at least $e^{-\delta^2\|x\|^2/2}$ times the normal density. Exchanging two slots swaps the two laws, so KL is symmetric and $\mathrm{KL}\le\frac12e^{\delta^2\|x\|^2/2}D\approx2.51\times10^{-6}$. By change of measure, error at most $\eta$ under both hypotheses needs an expected number of batches of at least $(1-2\eta)\log\frac{1-\eta}{\eta}/\mathrm{KL}=1{,}055{,}838.22$ for $\eta=0.05$. The value was enclosed with interval arithmetic.

**Relative-order certificate.** Let $t=(3,1,-1,-3)$ and decide by the sign of $\sum_rS_rt^\top Y_r$. Given the placements each term is normal with variance 20 and mean $A(P)/6$, with $A(P)=S\,t^\top Pt$. The law of $\sum_rA(P_r)$ follows from an exact convolution over 24 placements. The error is 0.05161 for 20 batches and 0.04749 for 21.

# Appendix B. No message: the menu of batches

Now nothing is recorded and even slots are lost. A menu of batches is a 0–1 matrix $A$ with one row per allowed batch and one column per candidate, and $r=N-\operatorname{rank}A$ is its nullity. Assume that every candidate is covered, columns are distinct, no candidate repeats within a batch, batches have at most $b$ elements and each possible mean vector has a single winner. For two vectors $x,y$ with different winners let $d(x,y)$ be the first power $k$ for which some batch sum of $k$-th powers differs, and $d^\star$ the largest such degree.

**Theorem 5.** *$d^\star\le\min\{b,\,2r+1\}$, and $2r+1$ is attained for every $r\ge1$.*

*Proof.* If all power sums up to $b$ agreed, Newton's identities would give the same multiset in every batch. The batches that contain the overall maximum form the column of the winner, columns are distinct, so the winners would coincide. Hence $d\le b$.

Let $S$ be the set of values in $x$ and $y$ and let $F(q)_i=q(x_i)-q(y_i)$ for functions $q$ on $S$, with $h=\dim\operatorname{Im}F$ and $\ell=\min\{h,r+1\}$. Pick $\ell$ independent rows of $F$. They read at most $2\ell$ points, so polynomials of degree at most $2\ell-1$ already realize every value there. Constants map to zero, so $F(t),\dots,F(t^{2\ell-1})$ span at least $\ell$ dimensions. If $h>r$, that exceeds the dimension $r$ of $\ker A$. If $h\le r$, the span is all of $\operatorname{Im}F$, which contains a vector outside $\ker A$ by the first part. Either way some power at most $2r+1$ separates.

For equality take $m=2r+1$, $z_j=\cos(2\pi j/m)$, candidates $u_j,v_j$ with means $(z,-z)$ or $(-z,z)$, the pairs $\{u_i,v_j\}$ with $j\equiv\pm i$, and the batch of all $u_j$. Pairs always show $\{a,-a\}$. The numbers $z_j$ are the roots of $T_m-1$ and $-z_j$ those of $T_m+1$, with $T_m$ the Chebyshev polynomial. These differ only in the constant term, so power sums agree below degree $m$ and differ by $m2^{2-m}$ at $m$. The nullity of this menu is $r$. $\square$

With means in a compact class, a positive gap and a fixed menu, the number of batches needed for error $\eta\le0.1$ is of order $\delta^{-2d^\star}\log(1/\eta)$ as $\delta\to0$. The lower bound follows from the expansion of the mixture in moment tensors, the upper bound from medians of Hermite estimates of power sums. The constants depend on the class and are not controlled, and the rate does not transfer to a GP prior, whose gap can be arbitrarily small.

One new batch can change the degree. With ten candidates, triples only and $\delta=\frac12$, the original menu needs at least 496 batches (a valid bound, not a tight one) and one added triple makes 15 enough. The degree drops from 3 to 1.

# References
