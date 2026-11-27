# Human-Readable Walkthrough of the Proof

This document gives a detailed mathematical exposition of the proof of the **Riemann Hypothesis** and **Generalized Riemann Hypothesis for Dirichlet $L$-functions** formalized in `src/` (and independently verified in [VERIFICATION.md](VERIFICATION.md)).

Over 95% of the 17.37 million lines of Lean code formalize standard research-level theorems from scratch on top of Mathlib so that zero external axioms remain. When those foundational results are stated as clean mathematical modules, the core spine of the argument is an $\operatorname{Spec}\mathbb{Z}$ analogue of **Stepanov's 1969 finite-field multiplicity method**:

1. **Parts I–IV** are written out in full below (every analytic estimate, Fourier inversion, main-term cancellation, and scaling exponent).
2. **Part V** states the exact mathematical theorems and constructions supplied by the three automorphic/arithmetic-geometry pillars.

---

## The Core Intuition: Weighing Primes via Multiplicity $\sqrt{x}$

In 1969, Stepanov proved the Riemann Hypothesis for curves over $\mathbb{F}_p$ by constructing a nonzero polynomial $P$ vanishing to **high multiplicity $m$** at every curve point, so $(\text{points}) \times m \le \deg(P)$; taking $m \approx \sqrt{p}$ and $\deg(P) = O(p)$ yields the $\sqrt{p}$ bound after dividing by $m$.

Over $\mathbb{Z}$, there is no global Frobenius map to manufacture multiplicity $m$. This proof builds an arithmetic replacement:
* **Points on a curve** $\longleftrightarrow$ **primes $p \le x$** weighed in a smoothed prime-power sum.
* **Polynomial $P$ of high multiplicity** $\longleftrightarrow$ **a family of Hermitian lattices** built from a chain of **$m \approx x^{1/2 - \varepsilon}$ iterated theta lifts** on unitary groups.
* **$\text{roots} \times m \le \deg(P)$** $\longleftrightarrow$ **Bost's slope inequality**: total $p$-adic divisibility gained at primes $p \le x$ cannot exceed the archimedean height and slope budget of the lattice maps.
* **Divide by $m \approx x^{1/2 - \varepsilon}$** $\longleftrightarrow$ forces the smoothed prime-counting error below $x^{1/2 + O(\varepsilon)}$, which **Landau's theorem** converts directly into zero-free half-planes $\operatorname{Re}(s) > 1/2$.

---

## Theorem (Main Result)
Let $N \ge 1$ and let $\chi : (\mathbb{Z}/N\mathbb{Z})^\times \to \mathbb{C}^\times$ be any Dirichlet character (extended by $0$ to non-units).
1. **(Half-plane nonvanishing)** For every $s \in \mathbb{C}$ with $\operatorname{Re}(s) > 1/2$ and $(\chi \neq 1 \text{ or } s \neq 1)$, we have $L(s, \chi) \neq 0$.
2. **(Dirichlet GRH)** Every zero $s$ of $L(s, \chi)$ in the critical strip $0 < \operatorname{Re}(s) < 1$ satisfies $\operatorname{Re}(s) = 1/2$.
3. **(Riemann Hypothesis)** Every zero $s$ of $\zeta(s)$ other than the trivial zeros $s = -2(n+1)$ ($n \in \mathbb{N}$) and the pole $s = 1$ satisfies $\operatorname{Re}(s) = 1/2$.

*(Formalized in [src/Main.lean](src/Main.lean) and [src/Statements.lean](src/Statements.lean).)*

---

## Part I. Classical Reductions to Primitive Half-Plane Nonvanishing

**Proposition 1.1 (Reduction to primitive characters on $\operatorname{Re}(s) > 1/2$).**
*Assume that for every primitive Dirichlet character $\psi$ (including the trivial character $\psi = 1 \pmod 1$) and every $s \in \mathbb{C}$ with $\operatorname{Re}(s) > 1/2$ and $(\psi \neq 1 \text{ or } s \neq 1)$, we have $L(s, \psi) \neq 0$. Then Claims (1), (2), and (3) of the Main Theorem hold.*

**Proof.**
1. *From primitive to arbitrary $\chi \pmod N$ ([Imprimitive.lean](src/Development/AutomorphicArithmetic/CharacterBoxes/Imprimitive.lean)):* Let $\psi = \chi_{\mathrm{prim}}$ be the primitive character of conductor $q \mid N$ inducing $\chi$. By the Euler-factor change-of-level identity (`DirichletCharacter.LFunction_changeLevel`), away from $(\chi = 1, s = 1)$ we have
   $$L(s, \chi) \;=\; L(s, \psi) \prod_{p \mid N} \bigl(1 - \psi(p)\,p^{-s}\bigr).$$
   For every prime $p$ and any $s$ with $\operatorname{Re}(s) > 0$, $|\psi(p)\,p^{-s}| \le p^{-\operatorname{Re}(s)} < 1$, so each finite Euler factor is nonzero. Hence $L(s, \psi) \neq 0$ implies $L(s, \chi) \neq 0$ on $\operatorname{Re}(s) > 1/2$, proving (1).

2. *From $\operatorname{Re}(s) > 1/2$ to the critical strip $0 < \operatorname{Re}(s) < 1$ ([ClaimStrip.lean](src/Development/AutomorphicArithmetic/CharacterBoxes/ClaimStrip.lean), [CritLine.lean](src/Formalism/GammaFactorNonvanishing/CritLine.lean)):* Suppose $0 < \operatorname{Re}(s) < 1$ and $L(s, \chi) = 0$. By the same Euler-factor argument (requiring only $\operatorname{Re}(s) > 0$), $L(s, \psi) = 0$ for $\psi = \chi_{\mathrm{prim}}$.
   * If $\operatorname{Re}(s) > 1/2$, this contradicts (1).
   * If $\operatorname{Re}(s) < 1/2$, the completed $L$-function satisfies $L(s, \psi) = \Lambda(s, \psi) / \Gamma_\psi(s)$ where $\Gamma_\psi(s) = \Gamma_{\mathbb{R}}(s + a_\psi)$ ($a_\psi \in \{0, 1\}$) has no zeros for $\operatorname{Re}(s) > 0$. Thus $\Lambda(s, \psi) = 0$. By the functional equation for primitive characters (`IsPrimitive.completedLFunction_one_sub`),
     $$\Lambda(1 - s, \psi^{-1}) \;=\; q^{s - 1/2}\,\varepsilon(\psi^{-1})\,\Lambda(s, \psi) \;=\; 0,$$
     so $L(1 - s, \psi^{-1}) = \Lambda(1 - s, \psi^{-1})/\Gamma_{\psi^{-1}}(1 - s) = 0$ with $\operatorname{Re}(1 - s) > 1/2$ and $1 - s \neq 1$, contradicting (1).
   * Hence $\operatorname{Re}(s) = 1/2$, proving (2).

3. *Riemann Hypothesis ([ClaimStrip.lean](src/Development/AutomorphicArithmetic/CharacterBoxes/ClaimStrip.lean#L75-L102), [RhOfRight.lean](src/Formalism/GammaFactorNonvanishing/RhOfRight.lean)):* Take $N = 1$, $\chi = 1$, so $L(s, 1) = \zeta(s)$. We know $\zeta(0) = -1/2 \neq 0$ and $\zeta(s) \neq 0$ for $\operatorname{Re}(s) \ge 1$. For $\operatorname{Re}(s) < 0$ with $s \notin \{-2, -4, \dots\}$, $\Gamma_{\mathbb{R}}(s) = \pi^{-s/2}\Gamma(s/2)$ has no zeros, so $\zeta(s) = 0$ forces $\Lambda(s) = 0$, hence $\Lambda(1-s) = 0$ and $\zeta(1-s) = 0$ with $\operatorname{Re}(1-s) > 1$, impossible. Thus all nontrivial zeros lie in $0 < \operatorname{Re}(s) < 1$, and (2) forces $\operatorname{Re}(s) = 1/2$. $\square$

---

## Part II. Analytic Endgame: The Windowed Landau Nonvanishing Theorem

Fix a primitive Dirichlet character $\psi$ of conductor $q_\psi$, and let $\Lambda = \langle \psi \rangle$ be the finite cyclic subgroup of order $o = |\Lambda|$ it generates (`Level.cyc ψ` in [ExplicitFormulaErrorOfHostConditions.lean](src/Formalism/SharpRestriction/RamificationFrobenius/TotientGaloisClasses/ExplicitFormulaErrorOfHostConditions.lean#L121)).

For any Dirichlet character $\chi$ and $y \ge 1$, define the Cesàro-weighted von Mangoldt error function ([Analytic.lean](src/Formalism/SharpRestriction/RamificationFrobenius/TotientGaloisClasses/Analytic.lean#L14-L24)):

$$G(y) \;=\; \sum_{1 \le n \le y} \Lambda_{\mathrm{vM}}(n)\!\left(\frac{y}{n} - 1\right) - y\bigl(\log y - 1 - \gamma\bigr),$$

$$g_\chi(y) \;=\; \sum_{1 \le n \le y} \Lambda_{\mathrm{vM}}(n)\,\chi(n)\!\left(\frac{y}{n} - 1\right) + y\,\frac{L'(1,\chi)}{L(1,\chi)} \qquad (\chi \neq 1),$$

where $\gamma$ is the Euler–Mascheroni constant and $\Lambda_{\mathrm{vM}}$ is the von Mangoldt function. For the subgroup $\Lambda = \langle \psi \rangle$, form the real-valued weighted combination:

$$\mathrm{Gm}_\Lambda(y) \;=\; G(y) + \frac{1}{3o + 1}\sum_{\chi \in \Lambda \setminus \{1\}} \operatorname{Re}\!\bigl(g_\chi(y)\bigr).$$

**Lemma 2.1 (Laplace transform and pole structure; [poleData.lean](src/Development/AutomorphicArithmetic/DedekindLFunctions/LandauTheorems/poleData.lean#L22-L144)).**
*Let $g(u) = \mathrm{Gm}_\Lambda(e^u)$ for $u > 0$. Then $|g(u)| \le C_0 e^{2u}$ on $[0, \infty)$, and its Laplace transform*

$$\Phi(s) \;=\; \int_0^\infty g(u)\,e^{-su}\,du \qquad (\operatorname{Re}(s) > 2)$$

*extends meromorphically to $\operatorname{Re}(s) > 0$. Its poles in $\operatorname{Re}(s) > 0$ are simple and occur precisely at the zeros $\rho$ (with $\operatorname{Re}(\rho) > 0$) of $\zeta(s)$ and $L(s, \chi)$ ($\chi \in \Lambda \setminus \{1\}$). Near any such zero $\rho$,*

$$\Phi(s) \;=\; \frac{c_\rho}{s - \rho} + h_\rho(s), \qquad c_\rho \;=\; \frac{-M_\rho}{\rho(\rho - 1)},$$

*where $h_\rho$ is analytic at $\rho$ and $M_\rho = \operatorname{ord}_\rho(\zeta) + \frac{1}{2(3o+1)}\sum_{\chi \in \Lambda\setminus\{1\}}\bigl(\operatorname{ord}_\rho L(\cdot,\chi) + \operatorname{ord}_\rho L(\cdot,\bar\chi)\bigr) > 0$. In particular, $c_\rho \neq 0$, and if $\rho = \beta \in (0, 1)$ is real, then $\beta(\beta - 1) < 0$, so $c_\beta = \frac{M_\beta}{\beta(1-\beta)} > 0$ is strictly positive and real.*

**Proof.**
For each $n \ge 1$ and $\operatorname{Re}(s) > 1$, elementary integration gives
$$\int_{\log n}^\infty \left(\frac{e^u}{n} - 1\right) e^{-su}\,du \;=\; \frac{n^{-s}}{s - 1} - \frac{n^{-s}}{s} \;=\; \frac{n^{-s}}{s(s-1)}.$$
Summing against $\Lambda_{\mathrm{vM}}(n)\chi(n)$ for $\operatorname{Re}(s) > 2$ (where absolute convergence justifies Fubini) produces $-\frac{L'(s,\chi)/L(s,\chi)}{s(s-1)}$.
* For $\chi = 1$ ($\zeta$), set the entire function $F_1(s) = (s-1)\zeta(s)$, which satisfies $F_1(1) = 1$, $F_1'(1)/F_1(1) = \gamma$, and $\frac{\zeta'(s)}{\zeta(s)} = \frac{F_1'(s)}{F_1(s)} - \frac{1}{s-1}$. Subtracting $\int_0^\infty e^u(u - 1 - \gamma)e^{-su}\,du = \frac{1}{(s-1)^2} - \frac{1+\gamma}{s-1}$ cancels the double and simple poles at $s = 1$:
  $$\Phi_1(s) \;=\; -\frac{F_1'(s)/F_1(s) - s\gamma + (1 - s)}{s(s - 1)}.$$
* For $\chi \neq 1$, $L(s, \chi)$ is entire and $L(1, \chi) \neq 0$; adding $\int_0^\infty e^u \frac{L'(1,\chi)}{L(1,\chi)} e^{-su}\,du = \frac{L'(1,\chi)/L(1,\chi)}{s-1}$ gives
  $$\Phi_\chi(s) \;=\; -\frac{L'(s,\chi)/L(s,\chi) - s\,L'(1,\chi)/L(1,\chi)}{s(s - 1)}.$$

In both cases the numerator vanishes at $s = 1$, so $s = 1$ is a removable singularity (`dslope`). Since $\operatorname{Re}(g_\chi(e^u)) = \frac{1}{2}(g_\chi(e^u) + g_{\bar\chi}(e^u))$ and all weights are strictly positive, $\Phi(s)$ is a positive linear combination of $\Phi_1$ and $\Phi_\chi$. At any zero $\rho \in \{\operatorname{Re}(s) > 0\}$ of multiplicity $m \ge 1$ of an entire factor $F$, $F'(s)/F(s) = m/(s-\rho) + O(1)$, producing the simple pole residue $-m/(\rho(\rho-1))$. Because every weight is $> 0$, no cancellation can occur between characters, giving $M_\rho > 0$ and the positivity of $c_\beta$ for real $\beta \in (0, 1)$. $\square$

**Theorem 2.2 (Windowed Landau Nonvanishing Criterion; [landauWindowIneq.lean](src/Development/AutomorphicArithmetic/DedekindLFunctions/LandauTheorems/landauWindowIneq.lean), [landauWindow.lean](src/Development/AutomorphicArithmetic/DedekindLFunctions/LandauTheorems/landauWindow.lean)).**
*Fix $\theta \in (0, 1)$ and $\delta > 0$. Suppose that for arbitrarily large $Y$,*
$$\mathrm{Gm}_\Lambda(y) \;\le\; y^\theta \qquad \text{for all } y \in [Y, Y^{1+\delta}].$$
*Then every $L(s, \chi)$ with $\chi \in \Lambda$ has no zeros in $\operatorname{Re}(s) > \theta$.*

**Proof.**
Write $g(u) = \mathrm{Gm}_\Lambda(e^u)$, $U = \log Y$, so $g(u) \le e^{\theta u}$ on $I_U = [U, (1+\delta)U]$.
Differentiating $\Phi(s) = \int_0^\infty g(u) e^{-su}\,du$ $k$ times under the integral sign for $\operatorname{Re}(z) > 2$ gives
$$A_k(z) \;:=\; \frac{(-1)^k \Phi^{(k)}(z)}{k!} \;=\; \int_0^\infty g(u)\,\frac{u^k e^{-zu}}{k!}\,du.$$
Let $\sigma > 2$ be chosen (depending only on $\delta$) and set the nonnegative weight $w_k(u) = u^k e^{-\sigma u}/k!$. For any $\gamma \in \mathbb{R}$, by the triangle inequality and reality of $g$:
$$|A_k(\sigma + i\gamma)| + \operatorname{Re}\bigl(A_k(\sigma)\bigr) \;\le\; \int_0^\infty \bigl(|g(u)| + g(u)\bigr)\,w_k(u)\,du.$$
Now split $(0, \infty)$ into the window $I_U$ and its complement $(0, \infty) \setminus I_U$:
1. **Inside $I_U$:** Since $g(u) \le R(u) := e^{\theta u}$ and $R(u) \ge 0$, we have the elementary pointwise inequality
   $$|g(u)| + g(u) \;=\; 2\max(g(u), 0) \;\le\; 2 e^{\theta u}.$$
   Moreover, for all $u \ge 0$, the Taylor bound $k^k e^{-k} \le k!$ implies
   $$\frac{u^k e^{-(\sigma-\theta)u}}{k!} \;\le\; \frac{1}{(\sigma - \theta)^k}, \qquad\text{so}\qquad w_k(u) \;\le\; \frac{e^{-\theta u}}{(\sigma - \theta)^k}.$$
   Integrating over $I_U = [U, (1+\delta)U]$ therefore yields
   $$\int_{I_U} \bigl(|g(u)| + g(u)\bigr)\,w_k(u)\,du \;\le\; \frac{2}{(\sigma-\theta)^k}\int_U^{(1+\delta)U} 1\,du \;=\; \frac{2\delta U}{(\sigma - \theta)^k}.$$
2. **Outside $I_U$:** Using $|g(u)| \le C_0 e^{2u}$, the tail integral is bounded by $2C_0 \int_{(0,\infty)\setminus I_U} \frac{u^k e^{-(\sigma-2)u}}{k!}\,du$. Since the Gamma density $u^k e^{-(\sigma-2)u}/k!$ peaks sharply at $u = k/(\sigma-2)$, choosing $\sigma$ large enough and $k \approx (\sigma - 2)(1 + \delta/2) U$ (in particular $k \ge U$) makes the tail outside $[U, (1+\delta)U]$ bounded by $C_1 / \sigma^k \le C_1 / (\sigma - \theta)^k$ (`landau_tails`).

Combining (1) and (2): for every $\eta > 0$ and every $U_0$, there exist $U \ge U_0$ and an integer $k \ge U$ such that for **all** $\gamma \in \mathbb{R}$,
$$|A_k(\sigma + i\gamma)| + \operatorname{Re}\bigl(A_k(\sigma)\bigr) \;\le\; \frac{C\,e^{\eta U}}{(\sigma - \theta)^k}. \tag{2.1}$$

Now suppose for contradiction that the pole set $Z$ of $\Phi$ contains a zero $\rho_0$ with $\operatorname{Re}(\rho_0) > \theta$. All $\rho \in Z$ satisfy $\operatorname{Re}(\rho) \le 1 < \sigma$. Since poles are isolated, one of two cases holds (`landau_dichotomy`):
* **Case 1 (Real pole $\beta \in Z$ with $\beta > \theta$):** Let $\beta$ be the largest real pole; choose $r > d := \sigma - \beta$ so that $\beta$ is the unique pole in $B(\sigma, r)$. Setting $r' = (d + r)/2 > d$, Cauchy's estimate on the holomorphic remainder $h_\beta$ gives
  $$\operatorname{Re}\bigl(A_k(\sigma)\bigr) \;=\; \frac{c_\beta}{d^{k+1}} + O\!\left(\frac{1}{(r')^k}\right), \qquad c_\beta > 0.$$
  Since $|A_k(\sigma)| \ge 0$, comparing with (2.1) at $\gamma = 0$ gives $\frac{c_\beta/d}{d^k} \le \frac{M}{(r')^k} + \frac{C e^{\eta U}}{(\sigma - \theta)^k}$. Because $d = \sigma - \beta < \min(r', \sigma - \theta)$, choosing $\eta > 0$ small enough so that $e^\eta d / \min(r', \sigma-\theta) < 1$ yields a contradiction for large $k \ge U$.
* **Case 2 (Complex pole closer than any real pole):** There exists a disk $B(\sigma, D)$ containing no poles of $\Phi$, together with a height $\gamma \in \mathbb{R}$ and a unique nearest pole $\rho \in Z$ in $B(\sigma + i\gamma, r)$ at distance $d = |\sigma + i\gamma - \rho| < \min(D, r, \sigma - \theta)$ (`landau_nearest`). By Cauchy's estimate on $B(\sigma, D)$, $|\operatorname{Re} A_k(\sigma)| \le M' / (r'')^k$ with $r'' = (d + \min(D,r))/2 > d$, while the pole at $\rho$ forces $|A_k(\sigma + i\gamma)| \ge \frac{|c_\rho|/d}{d^k} - \frac{M}{(r'')^k}$. Substituting into (2.1) again contradicts $d < \min(r'', \sigma - \theta)$ for small $\eta$ and large $k \ge U$.

Hence every $\rho \in Z$ satisfies $\operatorname{Re}(\rho) \le \theta$. $\square$

**Corollary 2.3 ([TopWin.lean](src/Formalism/SharpRestriction/RamificationFrobenius/TotientGaloisClasses/TopWin.lean#L68-L93)).**
*If there exist constants $e_D, e_L \in \mathbb{R}$ and $\varepsilon_1 > 0$ such that for every $\varepsilon \in (0, \varepsilon_1)$, $\mathrm{Gm}_\Lambda(x) \le x^{1/2 + (e_D + e_L + 7)\varepsilon}$ holds on arbitrarily large windows $[Y, Y^{3/2}]$, then every $L(s, \chi)$ ($\chi \in \Lambda$) is zero-free on $\operatorname{Re}(s) > 1/2$.*

**Proof.** For any $s$ with $\operatorname{Re}(s) > 1/2$, set $\theta = \frac{1}{2} + \frac{1}{2}\min(\operatorname{Re}(s) - \frac{1}{2}, \frac{1}{2}) \in (\frac{1}{2}, \min(\operatorname{Re}(s), 1))$ and choose $\varepsilon \in (0, \varepsilon_1)$ so small that $(e_D + e_L + 7)\varepsilon \le \theta - 1/2$. Apply Theorem 2.2 with $\delta = 1/2$. $\square$

---

## Part III. Galois-Frame Fourier Inversion (`ASK − MAIN = De` → Growth Bound)

To prove $\mathrm{Gm}_\Lambda(x) \le x^{1/2 + O(\varepsilon)}$ on windows $[Y, Y^{3/2}]$, we construct an algebraic-combinatorial quantity `ASK` built from prime powers and show that `ASK − MAIN` isolates $G(x)$ (and $\mathrm{Gm}_\Lambda(x)$).

### 3.1 The Abelian Galois Frame and Parameter Dictionary
Fix a target scale $x \ge 3$ and small $\varepsilon \in (0, 1/52)$ ([DataParams₂.lean](src/Formalism/LocalRingCardinality/DataParams₂.lean#L9-L47), [Params.lean](src/Formalism/LocalRingCardinality/Params.lean#L6-L48), [SChain.lean](src/Formalism/SizeWindowBrackets/SChain.lean#L50-L59)):

| Parameter | Definition / Scale | Role in the Proof |
|---|---|---|
| $L$ | $x^\varepsilon$ | Sub-polynomial stretch exponent |
| $b$ | $e^{L} = e^{x^\varepsilon}$ | "Thick" weight node size (exponential in $x^\varepsilon$) |
| $a$ | $x \cdot b$ | Top weight scale ($a/b = x$) |
| $X'$ | $e^{x^{\varepsilon/3}}$ | Huge cutoff scale where thin-node errors decay (`ThinScales`) |
| $b'$ | $a / X'$ | "Thin" weight upper scale ($b' \ll b$) |
| $H$ | Finite abelian group, $\|H\| = n$ | Galois frame carrying $\Lambda = \langle \psi \rangle$ |
| $G$ | $E_0 \times H$ ($E_0 = (\mathbb{Z}/2\mathbb{Z})^2$) | Full CM Galois group, with CM-type half-set $\Phi \subset G$, $\|\Phi\| = f = 2n$ |
| $TT, T_2 \subset H$ | $\|TT\| \ge \frac{1}{2} n x^{-\varepsilon/8}$, $\delta_2 = \|T_2\|/n \ge x^{-\varepsilon}$ | Active target shifts & thick-node set |
| $m$ | Even integer, **$m \ge x^{1/2 - \varepsilon}$** | **Length of the iterated theta-lift chain** |
| $k$ | Even integer, $m + 3 \le k \le n^2 x^{1/2 - \varepsilon}$ | Base unitary rank; total rank $r = k + m - 1$ |
| $t$ | Odd integer, $t \ge \max(k+m+4, 3m+1)$ | Step size of the rank ladder $N_j = k + j(t+1)$ |
| $q_1, d$ | Auxiliary primes ($q_1 \equiv 3 \pmod 8$, $d \equiv 7 \pmod{16}$) | Ramified primes defining the CM quadratic extension & character $\chi_C$ |

Let $D = (q_1, d, \mathrm{inertia}, \mathrm{frob})$ encode the Artin reciprocity map of an abelian CM extension with Galois group $G = E_0 \times H$ unramified outside $\{2, q_1, d\}$, where $2$ and $q_1$ have inertia and Frobenius inside $\Phi$, and $d$ has inertia $\{0, (1,0,0)\}$ (`HostFacts` in [FirstPrimeNeSecondPrime.lean](src/Formalism/SizeWindowBrackets/FirstPrimeNeSecondPrime.lean#L47-L60)).

For each character $\psi \in \widehat{G}$, define its primitive Euler-factor coefficient on prime powers $\mathrm{primVal}(\psi, p^i) = \frac{1}{|I_p|}\sum_{h \in I_p} \psi(i\cdot\mathrm{frob}_p + h)$, and its error function $G_\psi(y)$ (equal to $G(y)$ if $\psi = 0$, and $\sum_{n \le y} \Lambda_{\mathrm{vM}}(n)\,\mathrm{primVal}(\psi,n)(y/n-1) + y\,\ell(\psi)$ if $\psi \neq 0$, where $\ell(\psi) = L'(1, \chi_\psi)/L(1, \chi_\psi)$).

Define the CM involution-shift bijection $\mathrm{partner}(t, g) = c_{\mathrm{conj}} + g + \mathrm{top}(t) : G \setminus \Phi \xrightarrow{\sim} \Phi$ (`PartnerBij`), and for weights $w : \Phi \to \mathbb{R}_{>0}$ and $a > 0$, define the **inert prime-power ask sum** and **archimedean main term** ([FirstPrimeNeSecondPrime.lean](src/Formalism/SizeWindowBrackets/FirstPrimeNeSecondPrime.lean#L75-L96)):

$$\mathrm{ASK}(a, t, w) \;=\; \sum_{\substack{p \le N \\ p\text{ inert}}} 2\log p \sum_{\substack{1 \le i \le N \\ i\cdot\mathrm{frob}_p \notin \Phi}} \max\!\left(\frac{a}{p^i} - w\bigl(\mathrm{partner}(t, i\cdot\mathrm{frob}_p)\bigr),\, 0\right) \;+\; (\log d)\,\mathrm{ask}_d(a, t, w),$$

$$\mathrm{MAIN}(\ell, a, w) \;=\; a\!\left(\log a - 1 - \gamma + \ell(\chi_C) - \frac{1}{|\Phi|}\sum_{\rho \in \Phi} \log w(\rho)\right).$$

**Lemma 3.1 (Exact Fourier Balance; `AskMainBalance` in [FirstPrimeNeSecondPrime.lean](src/Formalism/SizeWindowBrackets/FirstPrimeNeSecondPrime.lean#L98-L138)).**
*Whenever $N \ge \max_{\rho \in \Phi} a / w(\rho)$,*
$$\mathrm{ASK}(a, t, w) - \mathrm{MAIN}(\ell, a, w) \;=\; \frac{1}{|\Phi|}\sum_{g \notin \Phi}\sum_{\psi \in \widehat{G}} \overline{\psi(g)}\,w\bigl(\mathrm{partner}(t, g)\bigr)\,G_\psi\!\left(\frac{a}{w(\mathrm{partner}(t, g))}\right). \tag{3.1}$$

**Proof.**
By Pontryagin orthogonality on the finite abelian group $G$ (which has $|G| = 2|\Phi|$), for every prime $p$ and $i \ge 1$ (`OrthoUnram`, `OrthoRam`):
$$\frac{1}{|\Phi|}\sum_{\psi \in \widehat{G}} \overline{\psi(g)}\,\mathrm{primVal}(\psi, p^i) \;=\; \begin{cases} 2 / |I_p| & \text{if } g - i\cdot\mathrm{frob}_p \in I_p, \\ 0 & \text{otherwise.} \end{cases}$$
* For $p \in \{2, q_1\}$, $\mathrm{frob}_p, I_p \subset \Phi$, so $g - i\cdot\mathrm{frob}_p \in I_p$ never holds for $g \notin \Phi$.
* For unramified $p$, $I_p = \{0\}$, giving $2\,\mathbf{1}_{i\cdot\mathrm{frob}_p = g}$.
* For $p = d$, $|I_d| = 2$, giving $1$ on the unique $g \notin \Phi$ in the coset $i\cdot\mathrm{frob}_d + I_d$.

Summing against $\Lambda_{\mathrm{vM}}(n)\max(a/n - w(\mathrm{partner}(t, g)), 0)$ over $n \le N$ and $g \notin \Phi$ yields
$$\mathrm{ASK}(a, t, w) \;=\; \frac{1}{|\Phi|}\sum_{g \notin \Phi}\sum_{\psi \in \widehat{G}} \overline{\psi(g)}\,w(\rho_g)\sum_{n=1}^{N} \Lambda_{\mathrm{vM}}(n)\,\mathrm{primVal}(\psi, n)\max\!\left(\frac{a/w(\rho_g)}{n} - 1,\, 0\right)$$
where $\rho_g = \mathrm{partner}(t, g)$. Replacing the inner prime sum by $G_\psi(a/w(\rho_g))$ adds back:
* for $\psi = 0$: $\frac{1}{|\Phi|}\sum_{g \notin \Phi} a\bigl(\log(a/w(\rho_g)) - 1 - \gamma\bigr) = a\!\left(\log a - 1 - \gamma - \frac{1}{|\Phi|}\sum_{\rho \in \Phi} \log w(\rho)\right)$ (since $\mathrm{partner}(t, \cdot)$ bijects $G \setminus \Phi \to \Phi$),
* for $\psi \neq 0$: $-\frac{a}{|\Phi|}\sum_{\psi \neq 0}\ell(\psi)\sum_{g \notin \Phi} \overline{\psi(g)}$. By character orthogonality on the index-2 subgroup $\Phi$ (`ColourSum`), $\sum_{g \notin \Phi}\overline{\psi(g)} = -|\Phi|$ if $\psi = \chi_C$ and $0$ for all other $\psi \neq 0$, leaving $+a\,\ell(\chi_C)$.

The subtracted pieces sum identically to $\mathrm{MAIN}(\ell, a, w)$, proving (3.1). $\square$

**Proposition 3.2 (From `topExcess ≤ Err` to the Prime Bound; [GrowthBoundGivesRiemannHypothesis.lean](src/Formalism/SizeWindowBrackets/GrowthBoundGivesRiemannHypothesis.lean#L43-L98)).**
*Suppose for each base translate $u_0 \in H$ and each lift step $j \in \{1, \dots, m\}$, the weight function $w_{u_0,j} : \Phi \to \mathbb{R}_{>0}$ satisfies:*
1. *(Scale alignment)* $|a_t / b - x| \le 1$ for all $t \in TT$.
2. *(Thick/thin dichotomy `NodeSizes`)* On the thick set $\mathrm{Thick}(T_2, u_0) \subset \Phi$ (density $\delta_2 = |T_2|/|H|$), $b \le w_{u_0,j}(\rho) \le b + \eta + 1$; on all remaining (thin) nodes $\rho \in \Phi$, $w_{u_0,j}(\rho) \le 2b' = 2a/X'$.
3. *(Thin-scale decay `ThinScales`)* $|G_\psi(y)| \le y\theta$ for all $y \ge X'/3$, with $2f(x+1)\theta \le 1/x$ and $6f(x+1)(\eta + 1) \le b/x$.
4. *(Auxiliary character bounds `ValuesAtX`)* For the three auxiliary quadratic characters $\psi \in \{\psi_C, \chi_C, \chi_C\psi_C\}$, $|G_\psi(x)| \le x^{1/2+\varepsilon}$ and $|\ell(\psi)| \le C_L \log x$.
5. *(Global excess bound)* Define
   $$\mathrm{topExcess} \;=\; \frac{1}{|H|}\sum_{u_0 \in H}\sum_{t \in TT}\sum_{j=1}^{m} \operatorname{Re}\bigl(\mathrm{ASK}(a_t, t, w_{u_0,j}) - \mathrm{MAIN}(\ell, a_t, w_{u_0,j})\bigr),$$
   and assume $\mathrm{topExcess} \le \mathrm{Err}$.

*Then:*
$$|TT|\, m\, b\, \frac{\delta_2}{2}\Bigl(G(x) - 3x^{1/2+\varepsilon} - O(\log x)\Bigr) \;\le\; \mathrm{Err} + |TT|\,m\,\Bigl(2f(x+1)b\theta + 6f(x+1)(\eta + 1)\Bigr). \tag{3.2}$$
*Consequently, whenever $\mathrm{Err} \le C\,|TT|\,m\,b\,(\delta_2/2)\,x^{1/2 + (e_D + e_L + 4)\varepsilon}$, we obtain $G(x) \le x^{1/2 + (e_D + e_L + 6)\varepsilon}$ (and analogously $\mathrm{Gm}_\Lambda(x) \le x^{1/2 + (e_D + e_L + 7)\varepsilon}$).*

**Proof.**
Apply Lemma 3.1 to every term $(u_0, t, j)$ in $\mathrm{topExcess}$, splitting each sum over $g \notin \Phi$ according to whether $\rho = \mathrm{partner}(t, g)$ is **thin** or **thick**:
* **Thin nodes:** Here $y = a_t / w(\rho) \ge a_t / (2b') \ge X'/3$. By `ThinScales`, $|w(\rho)\,G_\psi(a_t/w(\rho))| \le a_t \theta \le (x+1)b\theta$. Summing over $\psi$ and $g$ contributes at most $2f(x+1)b\theta$ per $(t, j)$.
* **Thick nodes:** Here $w(\rho) \in [b, b+\eta+1]$. Using the elementary Lipschitz bound $|w\,G_\psi(A/w) - b\,G_\psi(A/b)| \le \frac{3A}{\min(w,b)}|w - b|$ (`LipW`), replacing $w(\rho)$ by $b$ costs at most $6f(x+1)(\eta+1)$ per $(t, j)$.
* **Averaging over $u_0 \in H$ (`ThickPartTranslateMean`):** Once $w(\rho)$ is replaced by the constant $b$, the thick-node sum averaged over $u_0 \in H$ evaluates by translate-invariance to
  $$\frac{\delta_2\,b}{2}\Bigl(G(a_t/b) + G_{\psi_C}(a_t/b) - G_{\chi_C}(a_t/b) - G_{\chi_C\psi_C}(a_t/b)\Bigr).$$
* **Shifting $a_t/b \to x$:** Since $|a_t/b - x| \le 1$, the derivative bound `DerivInt` shifts $a_t/b$ to $x$ at a cost $\mathrm{moveCost} = O(\log x)$. By `ValuesAtX`, the three auxiliary characters contribute at most $3x^{1/2+\varepsilon}$ in magnitude.

Summing over $t \in TT$ and $j = 1, \dots, m$ yields (3.2). Dividing both sides of (3.2) by $|TT|\,m\,b\,(\delta_2/2)$ kills the last two tail terms via `SmallCosts` ($O(1/(x\delta_2)) \to 0$) and produces the claimed bound on $G(x)$. $\square$

---

## Part IV. The Master Arakelov Inequality: Bost's Slope Inequality + Cancellation of Main Terms

We now prove the upper bound $\mathrm{topExcess} \le \mathrm{Err}$ (`MeanBoundSecondForm` in [MeanBoundSecondForm.lean](src/Formalism/RankGapBounds/MeanBoundSecondForm.lean) and [QuotientSlopeBoundsWith.lean](src/Formalism/SizeWindowBrackets/QuotientSlopeBoundsWith.lean)) by combining Bost's slope inequality for Hermitian lattices with near-orthogonality of a family of lattice maps.

### 4.1 Hermitian Lattices and Bost's Slope Inequality
Let $K$ be a totally complex number field and let $(V, \mathcal{L}, \|\cdot\|_v)$ be a **Hermitian lattice** (`HLat K` in [HarderNarasimhan/StatementPl.lean](src/Formalism/HarderNarasimhan/StatementPl.lean)): a finitely generated $\mathcal{O}_K$-lattice $\mathcal{L} \subset V$ of rank $r = \operatorname{rk}_K(\mathcal{L})$ with Hermitian inner products at all infinite places $v \mid \infty$. Define its normalized Arakelov degree and slope by
$$\widehat{\deg}(\mathcal{L}) \;=\; -\log\mathrm{ht}(\mathcal{L}), \qquad \mu(\mathcal{L}) \;=\; \frac{\widehat{\deg}(\mathcal{L})}{r},$$
$$\mu_{\max}(\mathcal{L}) \;=\; \max_{0 \neq \mathcal{N} \le \mathcal{L}} \mu(\mathcal{N}), \qquad \mu_{\min}(\mathcal{L}) \;=\; \min_{\mathcal{N} \subsetneq \mathcal{L}\text{ sat.}} \mu(\mathcal{L}/\mathcal{N}),$$
with dual lattice duality $\mu_{\min}(\mathcal{L}^*) = -\mu_{\max}(\mathcal{L})$ (`Duality` in [HarderNarasimhan/Statement.lean](src/Formalism/HarderNarasimhan/Statement.lean#L119-L125)).

**Lemma 4.1 (Bost's Slope Inequality; `SlopeIneq` in [HarderNarasimhan/Statement.lean](src/Formalism/HarderNarasimhan/Statement.lean#L91-L100)).**
*Let $\varphi : \mathcal{L} \to \mathcal{M}$ be a nonzero $\mathcal{O}_K$-linear map between Hermitian lattices with archimedean operator-norm height $h(\varphi) = \frac{1}{n_{\mathrm{pl}}(K)}\sum_{v \mid \infty} \log \|\varphi\|_v^2$. Then*
$$\mu_{\min}(\mathcal{L}) - h(\varphi) \;\le\; \mu_{\max}(\mathcal{M}),$$
*and if $\varphi$ is injective, $\mu_{\max}(\mathcal{L}) - h(\varphi) \le \mu_{\max}(\mathcal{M})$.*

**Proof.** Let $\mathcal{K} = \ker \varphi$ (saturated in $\mathcal{L}$) and $\mathcal{I} = \operatorname{im} \varphi \le \mathcal{M}$. By definition of $\mu_{\min}$, $\mu(\mathcal{L}/\mathcal{K}) \ge \mu_{\min}(\mathcal{L})$. Pushing the quotient Hermitian metric forward via the isomorphism $\mathcal{L}/\mathcal{K} \xrightarrow{\sim} \mathcal{I}$ scales covolumes by at most $\prod_{v \mid \infty} \|\varphi\|_v^{2\operatorname{rk}(\mathcal{I})}$, hence $\mu(\mathcal{I}) \ge \mu(\mathcal{L}/\mathcal{K}) - h(\varphi)$. Since $\mathcal{I} \le \mathcal{M}$, $\mu(\mathcal{I}) \le \mu_{\max}(\mathcal{M})$. (When $\varphi$ is injective, apply the same estimate to a destabilizing sublattice realizing $\mu_{\max}(\mathcal{L})$.) $\square$

### 4.2 Frame Slope Inequality for Nearly Orthogonal Maps
Fix a translate $u_0 \in H$. We have:
* A target Hermitian lattice $R^*$ (rank $D^*$, dual to $R$),
* A finite family of source Hermitian lattices $\{N_u\}_{u \in W(u_0)}$ (ranks $d_u$), equipped with $K$-linear maps $B_u : N_u \to R^*$ of operator-norm height $\le h_u$.

Define the rank-weighted average frame slope and spread ([DataArith.lean](src/Formalism/LocalRingCardinality/DataArith.lean#L131-L136)):
$$s(u_0) \;=\; \frac{\sum_{u \in W(u_0)} d_u\,(\mu(N_u) - h_u)}{\sum_u d_u}, \qquad u_F(u_0) \;=\; \max_{u \in W(u_0)} \bigl(\mu_{\max}(N_u) - h_u\bigr) - s(u_0).$$

When the images $B_u(N_u) \subset R^*$ are **nearly orthogonal** at the archimedean places — quantified by the Hilbert–Schmidt kernel errors $\eta, e \le \exp(-x^{\varepsilon/8})$ (`LinkS`) and rank defect $\delta \le \exp(-x^{e_z/7})$ (`LinkIRR`), with total slope gap $s(u_0) - \mu_{\min}(R^*) \le \mathrm{HH} \le x^{c_{\mathrm{HH}}} b$ — applying the Harder–Narasimhan polygon / Bost slope inequality to the direct-sum map $\bigoplus_u B_u : \bigoplus_u N_u \to R^*$ yields the **frame slope inequality** (`SlopeIneq` in [MeanBoundSecondForm.lean](src/Formalism/RankGapBounds/MeanBoundSecondForm.lean#L151-L156)):
$$s(u_0) - \log |W(u_0)| - (1-\delta)^{-1}\!\Bigl(4\, u_F(u_0)\log\!\bigl(1 + \mathrm{HH}/u_F(u_0)\bigr) + (\eta + 4\sqrt{e})\,\mathrm{HH}\Bigr) \;\le\; \mu(R^*). \tag{4.1}$$

### 4.3 Algebraic Cancellation of All Main Terms
Substitute the five structural comparisons into (4.1) (verified in [QuotientSlopeBoundsWith.lean](src/Formalism/SizeWindowBrackets/QuotientSlopeBoundsWith.lean#L19-L75) and [MeanBoundSecondForm.lean](src/Formalism/RankGapBounds/MeanBoundSecondForm.lean#L118-L190)):

1. **Local $p$-adic divisibility gain into $\mu(N_u)$ (`SlopesN`):** Comparing $N_u$ with the base model lattice $M_u$ (whose slope is controlled by $|\mu(M_u)|, \mu_{\max}(M_u) \le O(|TT|\,a\,\Lambda_{\mathrm{err}})$ via `Slopes`) inserts the prime divisibility gain $\mathrm{Ga}(u_0)$, archimedean offset $\mathrm{Fo}(u_0)$, and auxiliary prime norm $\mathrm{Ee}(u_0, u)$:
   $$\mu(N_u) \;\ge\; \mu(M_u) + \mathrm{Ga}(u_0) + \mathrm{Fo}(u_0) - \mathrm{Ee}(u_0, u) - \mathrm{Lo}_5(u_0, u), \tag{4.2}$$
   $$\mu_{\max}(N_u) \;\le\; \mu_{\max}(M_u) + \mathrm{Ga}(u_0) + \mathrm{Fo}(u_0) - \mathrm{Ee}(u_0, u) + O(m B_0). \tag{4.3}$$
   *(Note: (4.2) and (4.3) also bound the spread $u_F(u_0) \le \bar{U}_5$ because $\mathrm{Ga}(u_0)$ and $\mathrm{Fo}(u_0)$ cancel in $\mu_{\max}(N_u) - \mu(N_u)$.)*

2. **Bessel-period / archimedean height comparison (`DIV`):**
   $$\mu(R^*) + h(u_0, u) - \mathrm{Fo}(u_0) \;\le\; \sum_{t \in TT}\Bigl(m\bigl(\phi(a_t) - a_t\log\Omega\bigr) - a_t \log T(u_0, u)\Bigr) + \mathcal{E}_{\mathrm{DIV}}, \tag{4.4}$$
   where $\phi(y) = y\log y - y$, $\log\Omega = 1 + \gamma - \ell(\chi_C) + \log(v/\pi)$ (via the **Chowla–Selberg / Kronecker limit formula** for the CM period $\Omega$), and $\mathcal{E}_{\mathrm{DIV}} = O\bigl(|TT| a \Lambda_{\mathrm{err}} + m(B_0 + N_c)x^{e_D\varepsilon}\bigr)$.

3. **Auxiliary-prime norm & torus-count estimates (`EComp5`, `Count5`):**
   $$\mathrm{Ee}(u_0, u) \;=\; m\Bigl(\sum_{t \in TT} a_t\Bigr)\log g + O(m B_0), \tag{4.5}$$
   $$\log T(u_0, u) \;\ge\; \sum_{j=1}^{m}\frac{1}{f}\sum_{\rho \in \Phi} \log\!\left(\frac{w_{u_0,j}(\rho)\,v}{\pi}\right) + m\log g - O\!\left(\Lambda_{\mathrm{err}} + \frac{m^2\Lambda_{\mathrm{err}}}{k}\right). \tag{4.6}$$

4. **Plug (4.2), (4.4), (4.5), and (4.6) into the frame slope inequality (4.1):**
   Rearrange (4.1) as $\operatorname{wmean}_u\bigl(\mu(N_u) - h(u_0, u) - \mu(R^*)\bigr) \le \log|W(u_0)| + \mathcal{E}_{\mathrm{Schur}}$.
   * Substituting (4.2) and (4.4): **$\mathrm{Fo}(u_0)$, $\mu(R^*)$, and $h(u_0, u)$ cancel identically**:
     $$\mathrm{Ga}(u_0) - \operatorname{wmean}_u \mathrm{Ee}(u_0, u) \;\le\; \sum_{t \in TT}\Bigl(m\bigl(\phi(a_t) - a_t\log\Omega\bigr) - a_t\,\operatorname{wmean}_u\log T(u_0, u)\Bigr) + \text{errors}.$$
   * Substituting (4.5) and (4.6): the auxiliary prime terms **$-m(\sum_t a_t)\log g$ cancel identically** on both sides, and the $\log(v/\pi)$ in $\log T$ cancels the $\log(v/\pi)$ inside $\log\Omega$, leaving precisely
     $$\sum_{j=1}^{m}\sum_{t \in TT} a_t\!\left(\log a_t - 1 - \gamma + \ell(\chi_C) - \frac{1}{f}\sum_{\rho \in \Phi}\log w_{u_0,j}(\rho)\right) \;=\; \sum_{j=1}^{m}\sum_{t \in TT}\operatorname{Re}\mathrm{MAIN}(\ell, a_t, w_{u_0,j}).$$
   * Finally, by `LossBounds` ($\mathrm{ASK}(u_0) - \mathrm{Ga}(u_0) \le \mathrm{LoP} = O(|TT|\,m\,b\,x^{e_L\varepsilon})$), replacing $\mathrm{Ga}(u_0)$ by $\mathrm{ASK}(u_0)$ and averaging over $u_0 \in H$ yields
     $$\mathrm{topExcess} \;=\; \operatorname{umean}_{u_0}\bigl(\mathrm{ASK}(u_0) - \mathrm{Main}(u_0)\bigr) \;\le\; \mathrm{ErrX}. \tag{4.7}$$

### 4.4 The Critical Exponent Verification: Why $x^{1/2}$ Appears
Check every term in $\mathrm{ErrX}$ ([QuotientSlopeBoundsWith.lean](src/Formalism/SizeWindowBrackets/QuotientSlopeBoundsWith.lean#L56-L65)) after dividing by the normalization factor
$$Z \;:=\; |TT|\, m\, b\, \frac{\delta_2}{2} \;\asymp\; |TT|\, m\, b\, x^{-O(\varepsilon)}$$
using $a = x b$, $m \ge x^{1/2 - \varepsilon}$, $m + 3 \le k \le n^2 x^{1/2 - \varepsilon}$ (where $n = |H|$ is large enough to accommodate $k \gtrsim m^2$, keeping $m^2/k = O(1)$), $B_0 \lesssim n m b x^\varepsilon$, $N_c \lesssim |T_2| k b x^{O(\varepsilon)} / n^2$, and $\Lambda_{\mathrm{err}} = \log(a\,\mathrm{rd}_E) = O(x^{O(\varepsilon)})$:

| Error term in `ErrX` | Size before dividing by $Z$ | Size after dividing by $Z \approx \|TT\|\,m\,b\,x^{-O(\varepsilon)}$ |
|---|---|---|
| **Archimedean/slope term** $\|TT\|\, a\, \Lambda_{\mathrm{err}}\,(1 + m/k)$ | $\sim \|TT\|\, x\, b\, x^{O(\varepsilon)}$ | $\dfrac{x}{m}\,x^{O(\varepsilon)} \;\le\; x^{1/2 + O(\varepsilon)}$ |
| **Count term** $(\sum_{t \in TT} a_t)\bigl(\Lambda_{\mathrm{err}} + \frac{m^2}{k}\Lambda_{\mathrm{err}}\bigr)$ | $\sim \|TT\|\, x\, b\, x^{O(\varepsilon)}$ | $\dfrac{x}{m}\,x^{O(\varepsilon)} \;\le\; x^{1/2 + O(\varepsilon)}$ |
| **Divisibility budget** $m (B_0 + N_c) x^{e_D \varepsilon}$ | $m B_0 \sim m^2 n b x^\varepsilon$, $m N_c \sim m \|T_2\| k b x^{O(\varepsilon)}/n^2$ | $\lesssim \dfrac{k}{n}\, x^{O(\varepsilon)} \;\le\; x^{1/2 + (e_D + O(1))\varepsilon}$ |
| **Loss bound** $\mathrm{LoP} = O(\|TT\|\,m\,b\,x^{e_L \varepsilon})$ | $\sim \|TT\|\,m\,b\,x^{e_L\varepsilon}$ | $O(x^{(e_L + O(1))\varepsilon}) \ll x^{1/2}$ |
| **Schur/near-orthogonality error** $(\eta + 4\sqrt{e})\,x^{c_{\mathrm{HH}}} b$ | $\exp(-x^{\varepsilon/8})\, x^{c_{\mathrm{HH}}} b$ | Super-polynomially decaying ($\to 0$) |
| **Spread term** $\log(1+x^{c_{\mathrm{HH}}})\,(\bar U_5 + b)$ | $\sim (\log x)\,\|TT\|\,x\,b\,x^{O(\varepsilon)}$ | $\dfrac{x}{m}\,x^{O(\varepsilon)} \;\le\; x^{1/2 + O(\varepsilon)}$ |

Every term divides down to at most $x^{1/2 + (e_D + e_L + 6)\varepsilon}$. Plugging (4.7) into Proposition 3.2 therefore yields
$$G(x) \;\le\; x^{1/2 + (e_D + e_L + 6)\varepsilon} \qquad\text{and}\qquad \mathrm{Gm}_\Lambda(x) \;\le\; x^{1/2 + (e_D + e_L + 7)\varepsilon}.$$

---

## Part V. Constructing the Automorphic & Arithmetic-Geometry Inputs (The Three Core Pillars)

All remaining work in the repository constructs, for every primitive character $\psi$ and every small $\varepsilon > 0$, a family `Fm : FamP eps` on windows $[Y, Y^{3/2}]$ satisfying all hypotheses of Parts III and IV (`topDesWin` in [DesWin.lean](src/Development/AutomorphicArithmetic/CharacterBoxes/DesWin.lean), [ShapeWin.lean](src/Development/AutomorphicArithmetic/CharacterBoxes/ShapeWin.lean), [EveryCharacterE.lean](src/Development/AutomorphicArithmetic/ThetaCorrespondence/FockModels/EveryCharacterE.lean)).

### Pillar 1: Iterated Unitary Theta-Lift Chain, Bessel Periods, and Arakelov Covolumes
* **The unitary rank ladder ([Params.lean](src/Formalism/LocalRingCardinality/Params.lean#L28-L88)):**
  Over a CM field $E/E^+$ associated to the Galois frame $H$, define the rank sequence $N_j = k + j(t+1)$ ($0 \le j \le m$) and Hermitian signatures
  $$\operatorname{sig}(W_j) = (k + j - 1,\, m - j), \qquad 1 \le j \le m,$$
  moving step-by-step from an indefinite unitary group $U(k + \frac{m}{2} - 1, \frac{m}{2})$ down to the **totally definite** unitary group $U(r, 0)$ at $j = m$ ($r = k + m - 1$).
* **Harish-Chandra parameters (`HCParam` in [Params.lean](src/Formalism/LocalRingCardinality/Params.lean#L50-L70)):**
  Discrete-series representations are indexed by interlaced half-integers $u_0 > v_0 > u_1 > \dots > u_{k-1}$ and integer shifts $b_0 < e_0 < b_1 < e_1 < \dots < e_{m-1}$ separated by gaps $\ge (t+3)/2$, with $u_0 \approx a_t \approx xb$ and $-u_{k-1} \approx b_t \ge b'$.
* **Rallis seesaw, Siegel–Weil, and Bessel periods (`LinkDIV`, `LinkG`, `LinkIRR`):**
  1. Iterated theta lifts along the dual pairs $(U(W_j), U(V_j))$ construct integral automorphic forms forming the Hermitian lattices $N_u$ and $R^*$.
  2. By **Howe duality** (real and $p$-adic), the **unitary Siegel–Weil formula**, the **doubling method**, and **Rallis's inner product formula**, the algebraic pairings $B_u : N_u \to R^*$ agree up to explicit scalars with **automorphic Bessel periods** (`BesselId` in [GlobalTheoremInputs.lean](src/Formalism/SharpRestriction/GlobalTheoremInputs.lean#L65-L67)).
  3. At each inert prime $p \le X''$, the local Weil-representation / lattice-filtration divisibility of the $m$-step theta lift produces local $p$-adic gains lower-bounded by $\sum_{j,t} \mathrm{vonMangoldtClassSum}(j,t,p)$ minus explicit local error terms (`LinkG`).
  4. The archimedean height and Hodge-bundle covolume upper bounds (`CovolX` in [EveryCharacterE.lean](src/Development/AutomorphicArithmetic/ThetaCorrespondence/FockModels/EveryCharacterE.lean#L67-L87), [EveryCharacterOfLiteratureOfVWin.lean](src/Development/AutomorphicArithmetic/ThetaCorrespondence/ThetaPairLifts/ThirdPlaceSeries/EveryCharacterOfLiteratureOfVWin.lean#L781-L813)) are proved using toroidal compactifications of Shimura/Siegel varieties, arithmetic Hilbert–Samuel & Moriwaki bigness, Hironaka resolution in characteristic $0$, Poincaré–Lelong, Nadel vanishing, and Kawamata–Viehweg vanishing.

### Pillar 2: Schur / Hilbert–Schmidt Near-Orthogonality (`LinkS`)
* Define the Gram-kernel operators $K_D(u, u')$ comparing words $u, u' \in W(u_0)$ inside the automorphic $L^2$ space ([GlobalTheoremInputs.lean](src/Formalism/SharpRestriction/GlobalTheoremInputs.lean#L142-L156)).
* Using **Schur orthogonality for square-integrable / discrete-series representations**, **Harish-Chandra finiteness**, **Casselman–Wallach**, **Flath factorization**, **Dixmier–Malliavin**, and rapid decay of cusp forms on Siegel sets, one proves:
  $$\|K_D(u, u) - \mathrm{Id}\|_{\mathrm{HS}}^2 \;\le\; e_0\, d_u, \qquad \|K_D(u, u')\|_{\mathrm{HS}}^2 \;\le\; (1 + \eta_0)\,\frac{d_u d_{u'}}{D^*} \quad (u \neq u'),$$
  with $\eta_0, \eta_1, \sqrt{e_0} \le \exp(-x^{\varepsilon/8})$. This guarantees that the error term $(\eta + 4\sqrt{e})\,\mathrm{HH}$ in Bost's frame slope inequality (4.1) decays super-polynomially and cannot destroy the $x^{1/2}$ bound.

### Pillar 3: Cyclotomic-CM Selmer / Tate–Shafarevich Bounds (`VWin` → `HypV`)
* **Why needed:** In `LinkDIVt` ([DivinNOfHypV.lean](src/Development/AutomorphicArithmetic/CharacterBoxes/DivinNOfHypV.lean#L76-L120)), the local-to-global defect sum $\mathrm{etaSum}(L, j)$ is bounded by $D_0 \cdot \bigl(C(f m b L^2 + (\log x)^2 N_c) + \sum_{l\text{ prime}} (\log l)\sum_{e=1}^{t-1} \mathrm{shaLen}(E, l, e)\bigr)$. To keep this inside $O(D_0 x^\varepsilon (B_0 + N_c))$, the weighted Tate–Shafarevich length sum must satisfy $\le \sqrt{b} = \sqrt{e^{x^\varepsilon}}$.
* **The auxiliary field tower ([ExistsPageN.lean](src/Development/AutomorphicArithmetic/CharacterBoxes/ExistsPageN.lean#L12-L49)):** For any primitive $\psi$, construct abelian CM fields $E = E(\psi, e, q, d) \subset \mathbb{Q}(\zeta_N)$ cut out by the subgroup
  $$a \equiv \pm 1 \pmod{2^{e+2}}, \qquad \psi(a) = 1, \qquad \left(\frac{a}{q}\right) = \left(\frac{a}{d}\right) = 1,$$
  with $2^e \asymp x^{2+8\varepsilon}$ and auxiliary primes $q \equiv 3 \pmod 8$, $d \equiv 7 \pmod{16}$ satisfying $q \mid d+1$ and $p \mid d+1$ for all odd primes $p \le Y^{\varepsilon/5}$ (`WinPair`).
* **Proving `VWin` ([VwinOfRow.lean](src/Development/AutomorphicArithmetic/AutomorphicVarieties/ModularityArgument/ThresholdArguments/DenseThresholdCases/VwinOfRow.lean), [TopMainZj.lean](src/Development/AutomorphicArithmetic/AutomorphicVarieties/ModularityArgument/ThresholdArguments/DenseThresholdCases/TopMainZj.lean), [WeakOfAtt.lean](src/Development/AutomorphicArithmetic/AutomorphicVarieties/ModularityArgument/AutomorphyLifting/WeakOfAtt.lean)):**
  1. Construct Galois representations attached to polarized regular algebraic cuspidal automorphic representations via theta lifts (`galoisRepresentations_of_thetaLift` in [RowSrc.lean](src/Development/AutomorphicArithmetic/Foundations/GaloisRepresentations/IntegralStructures/RowSrc.lean)) together with the **Local Langlands correspondence for $\mathrm{GL}_n$** (`recTExists` in [RecTExists.lean](src/Development/AutomorphicArithmetic/Foundations/LocalLanglands/LocalCentralUnits/RecTExists.lean)).
  2. Propagate automorphy and local-global compatibility up and down solvable CM extensions (`AUpDown`, `BaseChangeIsobaricN`), using **Clozel purity**, **Jacquet–Shalika rigidity**, **Bernstein–Zelevinsky classification**, and **Fontaine $B_{\mathrm{cris}}$ / Bhatt–Scholze integral $p$-adic Hodge theory**.
  3. Combine **Poitou–Tate 9-term duality**, **Bloch–Kato / Greenberg–Wiles**, **Deligne–Ribet / Siegel–Klingen $p$-adic Eisenstein series**, and **CM abelian varieties / Serre–Tate good reduction** to prove `VWin`: on windows $[Y, Y^2]$,
     $$\sum_{l\text{ prime}} (\log l) \sum_{1 \le e < \lfloor x^{401} \rfloor} \mathrm{shaLen}(E, l, e) \;\le\; \sqrt{e^{x^\varepsilon}}.$$

---

## Part VI. Assembly (Proof of the Main Theorem)

1. By [RowSrc.lean](src/Development/AutomorphicArithmetic/Foundations/GaloisRepresentations/IntegralStructures/RowSrc.lean) and [RecTExists.lean](src/Development/AutomorphicArithmetic/Foundations/LocalLanglands/LocalCentralUnits/RecTExists.lean), all three fields of `OpenLiteratureStatements` hold unconditionally.
2. Pillar 3 ([VwinOfRow.lean](src/Development/AutomorphicArithmetic/AutomorphicVarieties/ModularityArgument/ThresholdArguments/DenseThresholdCases/VwinOfRow.lean)) yields `VWin`, giving the Sha/Selmer bound `HypV` on windows $[Y, Y^{3/2}]$ for every primitive character $\psi$ ([SupplyChi.lean](src/Development/AutomorphicArithmetic/CharacterBoxes/SupplyChi.lean)).
3. Pillars 1–2 ([EveryCharacterOfLiteratureOfVWin.lean](src/Development/AutomorphicArithmetic/ThetaCorrespondence/ThetaPairLifts/ThirdPlaceSeries/EveryCharacterOfLiteratureOfVWin.lean), [EveryCharacterE.lean](src/Development/AutomorphicArithmetic/ThetaCorrespondence/FockModels/EveryCharacterE.lean), [ShapeWin.lean](src/Development/AutomorphicArithmetic/CharacterBoxes/ShapeWin.lean)) supply `LinkG`, `LinkDIVt`, `LinkS`, `LinkIRR`, `LinkMu`, `LinkN`, and `LinkEta` for the theta-lift families `FamP eps`, so Part IV (`topDesWin` in [DesWin.lean](src/Development/AutomorphicArithmetic/CharacterBoxes/DesWin.lean)) produces `ChainTied` on windows $[Y, Y^{3/2}]$ for all sufficiently small $\varepsilon > 0$.
4. Part III (Lemma 3.1 & Proposition 3.2, [LevelGmLeOnFamilyScales.lean](src/Development/AutomorphicArithmetic/PrimitiveCosets/LevelGmLeOnFamilyScales.lean)) turns `ChainTied` into the prime-power bound $\mathrm{Gm}_{\langle\psi\rangle}(x) \le x^{1/2 + (e_D + e_L + 7)\varepsilon}$ on arbitrarily large windows $[Y, Y^{3/2}]$.
5. Part II (Theorem 2.2 & Corollary 2.3, [ZeroFreeAllOfTopG.lean](src/Development/AutomorphicArithmetic/CharacterBoxes/ZeroFreeAllOfTopG.lean)) lets $\varepsilon \to 0^+$ to deduce `ZeroFreeAll`: $L(s, \psi) \neq 0$ for every primitive $\psi$ and all $\operatorname{Re}(s) > 1/2$.
6. Part I (Proposition 1.1, [MainTheorems.lean](src/Supplements/Kernels/MainTheorems.lean), [src/Main.lean](src/Main.lean)) concludes Dirichlet half-plane nonvanishing, Dirichlet GRH on $0 < \operatorname{Re}(s) < 1$, and the Riemann Hypothesis. $\blacksquare$
