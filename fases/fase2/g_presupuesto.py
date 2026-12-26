"""Cumulative budget: exhaustive check of 43/9, and the codes the model leaves out."""
import itertools, math, time
from fractions import Fraction as Q
import numpy as np
from scipy.optimize import minimize
from comun import partitions, save
from e_tramos import law


def value(m, bits):
    return law(m, min(2**bits, math.factorial(m)))[0]/(m-1)


def enumerate_budget(m, B, rounds):
    """Every multiset of message lengths with total B. No recursion."""
    full = math.ceil(math.log2(math.factorial(m)))
    v = [value(m, b) for b in range(full+1)]
    scored = [(sum(v[b] for b in split), split) for split in partitions(B, full) if len(split) <= rounds]
    best = max(s for s, _ in scored)
    return best, [list(p) for s, p in scored if s == best], len(scored)


def joint_code(m, B):
    """Mixed radix across rounds: alphabets L_1, L_2, ... with product at most 2^B."""
    F, gain = math.factorial(m), {}
    v = {L: law(m, L)[0]/(m-1) for L in range(2, F+1)}
    best = (Q(0), [])

    def visit(room, top, total, used):
        nonlocal best
        if total > best[0]:
            best = (total, used)
        # Value per log-message never beats full labels, hence this admissible bound.
        if float(total)+math.log(room)/math.log(F) <= float(best[0])+1e-12:
            return
        for L in range(min(top, room), 1, -1):
            visit(room//L, L, total+v[L], used+[L])
    visit(2**B, F, Q(0), [])
    return best


def per_log_message(m):
    """T(L)/log L is largest at L = m!: between corners T is affine and the ratio quasiconvex."""
    F = math.factorial(m)
    ratio = [float(law(m, L)[0])/math.log(L) for L in range(2, F+1)]
    assert np.argmax(ratio) == F-2
    return ratio[-1]*math.log(2)/(m-1)


def soft_messages(m, starts=24):
    """Largest |E_p P - J/m|^2/(m-1) per bit of KL(p|uniform), over all p on S_m."""
    S = np.array([np.eye(m)[list(p)].ravel()-1/m for p in itertools.permutations(range(m))])
    F, best = len(S), (0., None)

    def f(a):
        e = np.exp(a-a.max())
        p = e/e.sum()
        lp = np.log(np.maximum(p, 1e-300))
        c = p@S
        num, den = c@c/(m-1), p@lp+math.log(F)+1e-7       # keeps the 0/0 limit finite
        g = (2*S@c/(m-1))/den-num/den**2*(lp+1)
        return -num/den, -(p*(g-p@g))
    rng = np.random.default_rng(m)
    for i in range(starts):
        r = minimize(f, rng.normal(size=F)*rng.choice([.3, 1, 3]), jac=True, method='L-BFGS-B',
                     options=dict(maxiter=400))
        if -r.fun > best[0]:
            e = np.exp(r.x-r.x.max())
            best = (-r.fun, float(e.max()/e.sum()))
    return dict(per_bit=best[0]*math.log(2), largest_probability=best[1],
                full_label_per_bit=1/math.log2(F), small_message_limit=2*math.log(2)/(m-1)**2)


def main():
    t0 = time.perf_counter()
    best, designs, tried = enumerate_budget(4, 24, 24)
    assert best == Q(43, 9)
    joint, radix = joint_code(4, 24)
    best5, designs5, _ = enumerate_budget(5, 24, 24)
    out = dict(fixed_length_m4=dict(value=str(best), designs=designs, multisets=tried,
                                    one_bit_per_round=str(24*value(4, 1))),
               joint_code_m4=dict(value=str(joint), alphabets=radix, gain_over_fixed=float(joint/best-1),
                                  needs='five permutations buffered before the message is written'),
               fixed_length_m5=dict(value=str(best5), designs=designs5,
                                    one_bit_per_round=str(24*value(5, 1))),
               per_round_values={m: {b: str(value(m, b)) for b in range(1, 8)} for m in (4, 5)},
               full_label_is_best_per_log_message={m: per_log_message(m) for m in (3, 4, 5, 6)},
               soft_messages={m: soft_messages(m) for m in (2, 3, 4, 5)})
    save('g_presupuesto', out, t0)


if __name__ == '__main__':
    main()
