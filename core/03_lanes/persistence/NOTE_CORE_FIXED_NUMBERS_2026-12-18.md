# What the store law fixes that the field leaves free (2026-12-18, owner: "Back to core")

Written by Claude Opus 5.5. No calculation yet: physics in words first (author rule, 2026-11-30). Scan of the
store-law waves SW1-SW7, RC4 and T054.

## 1. What is already fixed and confirmed

SW1 step 4: with linear growth and an intake that does not depend on the resource level, the swing frequency
is omega0^2 = G(R0)/tau, the growth on the unconsumed resource times the refill rate, **free of the
consumer's self-limit**. T054 confirmed this for the SH annual BAM (L2). The field's oscillator (Moon et al.
2021; Pedlosky) has the same form, so the frequency alone is not a type-2 number.

## 2. Three candidates (AI choice; each said in words)

**(a) Phase lag between resource and consumer.** In the swing, the gradient peaks first and the storms peak
later. In the two-store law, how much later is fixed by three things: the swing frequency, the total damping,
and the refill time tau. Both the frequency and the damping are measured (Thompson and Barnes 2014); tau_b is
set by the radiative time, not fitted. So the law gives the lag from numbers the field has, plus one
external time. The field's one-variable BAM oscillator (Thompson and Barnes) has no lag at all, because it
has only the eddy variable; whether Moon's two-variable model fixes it the same way must be checked.
Extremes: no self-limit gives a quarter-cycle lag; strong self-limit gives a small lag.

**(b) Share of the damping that is the consumer's own.** The total damping of the swing is the refill rate
plus the consumer's self-limit. With tau_b known from outside, the self-limit is what is left. The law then
says the self-limit must be positive; if measured damping is below 1/(2 tau_b) the two-store reading fails
outright (the Mars check used this floor). This is a consistency bound, not a new number.

**(c) How the period moves when the forcing changes.** omega0^2 is proportional to the unconsumed growth, so
a trend in the eddy-free baroclinicity (from forcing alone) gives a trend in the period, with slope one in
log-log, whatever the consumer constants. Risk: the seasonal line showed that the storms partly make their
own gradient, so "forcing alone" may again not be clean.

## 3. AI recommendation

(a) is the strongest: it uses only quantities the field has measured plus the externally set tau_b, and the
field's standard one-variable oscillator says nothing about it. Before any derivation: check whether Thompson
and Barnes 2014 or Moon et al. 2021 already report the lag between baroclinicity and eddy energy, and
whether Moon's model fixes it.

## 4. Lag check (2026-12-18, owner: "Check the lag")

Read: Moon, Manucharyan and Dijkstra 2021 (arXiv 2102.04277, section III.2, eqs. 34-35) and Marcheggiani,
Ambaum and Messori 2022 (QJRMS, PMC9302984).
- **AI error in section 2(a):** the note said the Thompson-Barnes oscillator has only the eddy variable and
  so no lag. Wrong. Thompson and Barnes 2014 is already a two-variable model, as Moon et al. write it:
  d<vT>/dt = -alpha b + noise, db/dt = mu <vT> - b/r. A linear two-variable oscillator fixes the phase lag
  between b and <vT> from its own constants, so the field's model already gives a lag.
- Observed side: Novak et al. 2017 and Marcheggiani et al. 2022 show the predator-prey loop in data
  (baroclinicity builds past about 0.5 per day, heat flux shoots up and erodes it), with the nonlinear
  oscillator of Ambaum and Novak 2014. The lag is a known, observed feature.
- **Verdict on (a): B1 yes.** The lag alone is not a type-2 number.
- What is left (it is candidate (b)): Thompson-Barnes put all damping on the gradient (1/r, fitted) and
  none on the eddies. The store law puts 1/tau_b on the gradient, with tau_b fixed from outside, and the
  remainder on the eddies as their self-limit. For the same frequency and total damping, the two splits
  give different lags. So the testable question is one number: does the recovery time r that the field
  fits equal the external radiative restoring time? If yes, the store law and Thompson-Barnes agree. If r
  is shorter than the radiative time, the store law needs a positive eddy self-limit, and the lag tells
  how big it is. Not yet checked: the published r and the radiative time for the same layer.
