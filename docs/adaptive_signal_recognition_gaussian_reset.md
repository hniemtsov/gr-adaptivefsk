# Adaptive FSK recognition with a fixed initial mean and nonzero covariance

The model has three modes. The first tone in noise represents physical bit 1. The second tone in noise represents physical bit 0. The third mode represents silence. The two unknown, constant frequency parameters are estimated jointly with mode recognition and state filtering.

Whenever the mode switches to a tone, the state of the new segment is independent of the previous state given the frequencies. A fixed initial mean and a positive-definite covariance are specified. A delta prior fixes the initial state, while a nonzero covariance lets observations correct the state and thereby adjust its phase and amplitude. The accumulated frequency distribution is carried across mode changes.

The derivation separates the exact joint recursion, the analytical integration of the Gaussian branches, and the approximations required for a finite-dimensional implementation.

## 1. Signal, modes, and initial distribution

Within a segment of tone $j=1,2$, the signal follows this recurrence.

$$
s_m=a_js_{m-1}-s_{m-2},
\qquad
a_j=2\cos\omega_j,
\qquad
0<\omega_j<\pi.
\tag{1}
$$

The common parameter vector is constant.

$$
\mathbf a=\begin{pmatrix}a_1\\a_2\end{pmatrix},
\qquad
\mathbf a_m=\mathbf a_{m-1}.
\tag{2}
$$

The three modes are defined below.

$$
\lambda_m\in\{\theta_1,\theta_2,\theta_3\},
\qquad
\begin{cases}
\theta_1:&\text{physical bit 1 (first tone plus noise)},\\
\theta_2:&\text{physical bit 0 (second tone plus noise)},\\
\theta_3:&\text{no transmission (noise only)}.
\end{cases}
\tag{3}
$$

The transition probabilities are known and independent of the state and parameters.

$$
\pi_{ij,m}
=P(\lambda_m=\theta_j\mid\lambda_{m-1}=\theta_i),
\qquad
\sum_{j=1}^{3}\pi_{ij,m}=1.
\tag{4}
$$

The first index denotes the previous mode. A mode change starts a new segment. A self-transition continues the current segment. If a restart can occur within the same mode, it requires an additional indicator or a separate component of the transition kernel.

We retain the following notation.

$$
Z_m=\begin{pmatrix}s_m\\s_{m-1}\end{pmatrix},
\qquad
F(a_j)=\begin{pmatrix}a_j&-1\\1&0\end{pmatrix},
\qquad
H=\begin{pmatrix}1&0\end{pmatrix},
\qquad
Z_m=F(a_j)Z_{m-1}.
\tag{5}
$$

The state dynamics apply when the same segment continues. On a mode change, the new state vector is specified independently. Its second component belongs to the new tone and is initialized with that segment.

Each tone has a fixed initial mean and covariance.

$$
Z_{\star,j}
=\begin{pmatrix}\bar s_{1,j}\\\bar s_{0,j}\end{pmatrix},
\qquad
P_{0,j}\succ0,
\qquad
\frac{\partial Z_{\star,j}}{\partial a_k}=0,
\qquad
\frac{\partial P_{0,j}}{\partial a_k}=0.
\tag{6}
$$

The observation model gives a likelihood for each mode.

$$
\begin{aligned}
y_m&=
\begin{cases}
HZ_m+n_m,&\lambda_m=\theta_1,\theta_2,\\
n_m,&\lambda_m=\theta_3,
\end{cases}
\qquad n_m\sim\mathcal N(0,R),\quad R>0,\\
L_m^{(j)}(Z)&=\mathcal N(y_m;HZ,R),\qquad j=1,2,\\
L_m^{(3)}&=\mathcal N(y_m;0,R).
\end{aligned}
\tag{7}
$$

The noise samples are independent across time and independent of the hidden process. The observation history is denoted by $\mathbf y_m=(y_1,\ldots,y_m)$.

The new state has the following distribution.

$$
\boxed{
q_j(Z\mid\mathbf a)=q_j(Z)
=\mathcal N(Z;Z_{\star,j},P_{0,j}),
\qquad j=1,2.
}
\tag{8}
$$

Its conditional mean and covariance are given by (9).

$$
\mathbb E[Z_{\mathrm{new}}\mid\mathbf a]=Z_{\star,j},
\qquad
\operatorname{Cov}(Z_{\mathrm{new}}\mid\mathbf a)=P_{0,j}.
\tag{9}
$$

Only the means are fixed. The actual initial samples can vary. Even a zero mean is admissible with a nonzero covariance. For a normalized signal, a first choice is $P_{0,1}=P_{0,2}=I_2$, as in the earlier program. A common nonzero initial mean is $Z_{\star,1}=Z_{\star,2}=(0.5,-0.5)^\top$. These values set the initial approximation.

## 2. Joint distribution and transitions

Define the joint posterior distribution.

$$
w_m(\theta_j,Z,\mathbf a)\,dZ\,d\mathbf a
=P\{\lambda_m=\theta_j,\ Z_m\in dZ,\ \mathbf a\in d\mathbf a
\mid\mathbf y_m\}.
\tag{10}
$$

The joint distribution satisfies the normalization condition (11).

$$
\sum_{j=1}^{3}\int_{\mathcal A}\int
w_m(\theta_j,Z,\mathbf a)\,dZ\,d\mathbf a=1,
\qquad
\mathcal A\subset(-2,2)^2.
\tag{11}
$$

The noise-only mode uses a dummy zero state. The state transition kernel is given by (12).

$$
\boxed{
v_{ij,m}(Z\mid Z',\mathbf a)=
\begin{cases}
\delta^{(2)}(Z-F(a_j)Z'),&i=j,\quad j=1,2,\\
\mathcal N(Z;Z_{\star,j},P_{0,j}),&i\ne j,\quad j=1,2,\\
\delta^{(2)}(Z),&j=3.
\end{cases}
}
\tag{12}
$$

Given $\mathbf a$, the restart state is independent of the previous state, including when a tone returns after other segments. The frequencies are carried forward.

$$
\boxed{
p(\theta_j,Z,\mathbf a\mid\theta_i,Z',\mathbf a')
=
\pi_{ij,m}v_{ij,m}(Z\mid Z',\mathbf a)
\delta^{(2)}(\mathbf a-\mathbf a').
}
\tag{13}
$$

## 3. Exact joint recursion

The prediction step gives (14).

$$
\begin{aligned}
w_{m\mid m-1}(\theta_j,Z,\mathbf a)
={}&\sum_{i=1}^{3}\iint
p(\theta_j,Z,\mathbf a\mid\theta_i,Z',\mathbf a')\\
&\hspace{18mm}\times
w_{m-1}(\theta_i,Z',\mathbf a')\,dZ'\,d\mathbf a'.
\end{aligned}
\tag{14}
$$

Integrating over $\mathbf a'$ gives (15).

$$
w_{m\mid m-1}(\theta_j,Z,\mathbf a)
=\sum_{i=1}^{3}\pi_{ij,m}
\int v_{ij,m}(Z\mid Z',\mathbf a)
w_{m-1}(\theta_i,Z',\mathbf a)\,dZ'.
\tag{15}
$$

The current observation updates the joint distribution according to (16).

$$
w_m(\theta_j,Z,\mathbf a)
=C_mL_m^{(j)}(Z)\,
w_{m\mid m-1}(\theta_j,Z,\mathbf a).
\tag{16}
$$

The overall normalizing constant is given by (17).

$$
C_m^{-1}
=\sum_{j=1}^{3}\int_{\mathcal A}\int
L_m^{(j)}(Z)w_{m\mid m-1}(\theta_j,Z,\mathbf a)
\,dZ\,d\mathbf a
=p(y_m\mid\mathbf y_{m-1}).
\tag{17}
$$

The general recursion retains the form in (18).

$$
\boxed{
\begin{aligned}
w_m(\theta_j,Z,\mathbf a)
={}&C_mL_m^{(j)}(Z)\\
&\times\sum_{i=1}^{3}\pi_{ij,m}
\int v_{ij,m}(Z\mid Z',\mathbf a)
w_{m-1}(\theta_i,Z',\mathbf a)\,dZ',
\qquad j=1,2,3.
\end{aligned}
}
\tag{18}
$$

## 4. Integrating out the previous state

Define the marginal density and the incoming probability mass as in (19).

$$
W_m(\theta_j,\mathbf a)=\int w_m(\theta_j,Z,\mathbf a)\,dZ,
\qquad
E_{j,m}(\mathbf a)=\sum_{i\ne j}\pi_{ij,m}W_{m-1}(\theta_i,\mathbf a).
\tag{19}
$$

Since $\det F(a_j)=1$, the joint posterior for $j=1,2$ takes the form in (20).

$$
\boxed{
\begin{aligned}
w_m(\theta_j,Z,\mathbf a)
=C_mL_m^{(j)}(Z)\Big[
&\pi_{jj,m}w_{m-1}(\theta_j,F^{-1}(a_j)Z,\mathbf a)\\
&+q_j(Z)E_{j,m}(\mathbf a)
\Big].
\end{aligned}
}
\tag{20}
$$

Here $F^{-1}(a_j)=\begin{pmatrix}0&1\\-1&a_j\end{pmatrix}$. The noise-only mode gives (21).

$$
w_m(\theta_3,Z,\mathbf a)
=C_m\mathcal N(y_m;0,R)\delta^{(2)}(Z)
\sum_i\pi_{i3,m}W_{m-1}(\theta_i,\mathbf a).
\tag{21}
$$

The new state density $q_j$ is multiplied by the accumulated frequency mass $E_{j,m}(\mathbf a)$. The original prior $W_0(\mathbf a)$ is used at initialization.

## 5. Two Gaussian branches for each tone mode

For fixed parameters, approximate the conditional state distribution by (22).

$$
p(Z_{m-1}\mid\theta_j,\mathbf a,\mathbf y_{m-1})
\approx
\mathcal N(Z_{m-1};\hat Z_{j,m-1}(\mathbf a),P_{j,m-1}(\mathbf a)).
\tag{22}
$$

Equation (23) gives the continuation branch $C$.

$$
\hat Z_{j,m}^{C,-}=F(a_j)\hat Z_{j,m-1},
\qquad
P_{j,m}^{C,-}=F(a_j)P_{j,m-1}F^\top(a_j).
\tag{23}
$$

Equation (24) gives the restart branch $N$.

$$
\boxed{
\hat Z_{j,m}^{N,-}=Z_{\star,j},
\qquad
P_{j,m}^{N,-}=P_{0,j}.
}
\tag{24}
$$

The signal equation remains homogeneous. The nonzero initial covariance represents uncertainty in the initial state. The dynamics are deterministic given that state.

### Analytical integration

For either branch $b\in\{C,N\}$, integrate over the state as in (25).

$$
\ell_{j,m}^b
=\int
\mathcal N(y_m;HZ,R)\,
\mathcal N(Z;\hat Z_{j,m}^{b,-},P_{j,m}^{b,-})\,dZ.
\tag{25}
$$

Temporarily drop the indices. The exponent of the product of Gaussian densities takes the form in (26).

$$
\begin{aligned}
&-\frac12\left[
(Z-\hat Z^-)^\top(P^-)^{-1}(Z-\hat Z^-)
+(y-HZ)^\top R^{-1}(y-HZ)
\right]\\
&\qquad=-\frac12\left[Z^\top MZ-2d^\top Z+c\right],\\
M&=(P^-)^{-1}+H^\top R^{-1}H,\\
d&=(P^-)^{-1}\hat Z^-+H^\top R^{-1}y,\\
c&=(\hat Z^-)^\top(P^-)^{-1}\hat Z^-+y^\top R^{-1}y.
\end{aligned}
\tag{26}
$$

Completing the square gives $P^+=M^{-1}$ and $\hat Z^+=M^{-1}d$. The normalized Gaussian density integrates to one over $Z$. Simplifying the determinants and the quadratic form gives (27).

$$
\boxed{
\begin{aligned}
\varepsilon_{j,m}^b&=y_m-H\hat Z_{j,m}^{b,-},\\
S_{j,m}^b&=R+HP_{j,m}^{b,-}H^\top,\\
\ell_{j,m}^b(\mathbf a)
&=\frac{1}{\sqrt{2\pi S_{j,m}^b}}
\exp\!\left[-\frac{(\varepsilon_{j,m}^b)^2}{2S_{j,m}^b}\right].
\end{aligned}
}
\tag{27}
$$

Equation (28) is the equivalent identity for the product of the densities.

$$
\mathcal N(y;HZ,R)\mathcal N(Z;\hat Z^-,P^-)
=\mathcal N(y;H\hat Z^-,R+HP^-H^\top)
\mathcal N(Z;\hat Z^+,P^+).
\tag{28}
$$

The integral and state update are exact for the given Gaussian predictive density.

### Updating each branch

$$
\boxed{
\begin{aligned}
G_{j,m}^b&=P_{j,m}^{b,-}H^\top(S_{j,m}^b)^{-1},\\
\hat Z_{j,m}^{b,+}
&=\hat Z_{j,m}^{b,-}+G_{j,m}^b\varepsilon_{j,m}^b,\\
P_{j,m}^{b,+}
&=(I-G_{j,m}^bH)P_{j,m}^{b,-}(I-G_{j,m}^bH)^\top
+G_{j,m}^bR(G_{j,m}^b)^\top.
\end{aligned}
}
\tag{29}
$$

The last line is the Joseph form. In exact arithmetic it equals $P^- -P^-H^\top S^{-1}HP^-$.

Equation (30) specializes the update to a new segment.

$$
\boxed{
\begin{aligned}
\ell_{j,m}^N
&=\mathcal N(y_m;HZ_{\star,j},R+HP_{0,j}H^\top),\\
\hat Z_{j,m}^{N,+}
&=Z_{\star,j}
+\frac{P_{0,j}H^\top}{R+HP_{0,j}H^\top}
(y_m-HZ_{\star,j}).
\end{aligned}
}
\tag{30}
$$

With $P_{0,j}=I_2$, the initial observation variance is $R+1$. The first sample directly corrects the first component. Subsequent state propagation creates cross-covariance and allows both components to be corrected.

The initial likelihood is frequency-independent because $Z_{\star,j}$ and $P_{0,j}$ are both frequency-independent.

## 6. Mode probabilities and state merging

Define the marginal density, conditional mode probability, and their product as in (31).

$$
W_m(\mathbf a)=\sum_j W_m(\theta_j,\mathbf a),
\qquad
\alpha_{j,m}(\mathbf a)
=P(\lambda_m=\theta_j\mid\mathbf a,\mathbf y_m),
\qquad
W_m(\theta_j,\mathbf a)=W_m(\mathbf a)\alpha_{j,m}(\mathbf a).
\tag{31}
$$

The factorization is conditional and allows the mode and parameters to be dependent.

For fixed parameters, (32) gives the probability of entering a new segment.

$$
e_{j,m}(\mathbf a)
=\sum_{i\ne j}\pi_{ij,m}\alpha_{i,m-1}(\mathbf a).
\tag{32}
$$

Equation (33) gives the unnormalized current mode probabilities and the total likelihood.

$$
\boxed{
\begin{aligned}
U_{j,m}(\mathbf a)
&=\pi_{jj,m}\alpha_{j,m-1}(\mathbf a)\ell_{j,m}^C(\mathbf a)
+e_{j,m}(\mathbf a)\ell_{j,m}^N,
\qquad j=1,2,\\
U_{3,m}(\mathbf a)
&=\mathcal N(y_m;0,R)\sum_i\pi_{i3,m}\alpha_{i,m-1}(\mathbf a),\\
D_m(\mathbf a)&=\sum_{j=1}^{3}U_{j,m}(\mathbf a),\\
\alpha_{j,m}(\mathbf a)&=\frac{U_{j,m}(\mathbf a)}{D_m(\mathbf a)}.
\end{aligned}
}
\tag{33}
$$

Equation (34) gives the continuation and restart weights within the current tone mode.

$$
\beta_{j,m}^C
=\frac{\pi_{jj,m}\alpha_{j,m-1}\ell_{j,m}^C}{U_{j,m}},
\qquad
\beta_{j,m}^N
=\frac{e_{j,m}\ell_{j,m}^N}{U_{j,m}}.
\tag{34}
$$

Skip any branch with zero mass. Approximate the mixture of updated states by a single Gaussian density with the same first two moments.

$$
\boxed{
\begin{aligned}
\hat Z_{j,m}
&=\sum_{b\in\{C,N\}}\beta_{j,m}^b\hat Z_{j,m}^{b,+},\\
P_{j,m}
&=\sum_{b\in\{C,N\}}\beta_{j,m}^b
\left[
P_{j,m}^{b,+}
+(\hat Z_{j,m}^{b,+}-\hat Z_{j,m})
(\hat Z_{j,m}^{b,+}-\hat Z_{j,m})^\top
\right].
\end{aligned}
}
\tag{35}
$$

The term involving the difference between means accounts for uncertainty about whether the segment continued or restarted.

For a known mode history, the Gaussian prediction and update are exact. With an unknown history, the exact distribution is a Gaussian mixture. Reducing that mixture to a single density in (22) and (35) is an approximation that limits memory use and computational cost. All transitions from other modes into a given tone share one branch $N$ because they use the same initial distribution.

## 7. Retaining and updating the frequency distribution with a Gaussian approximation

Equation (36) updates the frequency distribution.

$$
\boxed{
W_m(\mathbf a)
=\frac{D_m(\mathbf a)W_{m-1}(\mathbf a)}
{\displaystyle\int_{\mathcal A}
D_m(\mathbf b)W_{m-1}(\mathbf b)\,d\mathbf b}.
}
\tag{36}
$$

On a mode change, carry forward $W_{m-1}(a_1,a_2)$, the frequency estimates, their covariance, and the accumulated sensitivities. A sample in a known noise-only mode supplies no direct frequency information. When the mode is uncertain, the sample can change the weights of the frequency hypotheses.

Approximate the previous marginal by a Gaussian and define the log-likelihood as in (37).

$$
W_{m-1}(\mathbf a)
\approx\mathcal N(\mathbf a;\hat{\mathbf a}_{m-1},K_{m-1}),
\qquad
Q_m(\mathbf a)=\ln D_m(\mathbf a).
\tag{37}
$$

Let $K_m$ denote the parameter covariance and $P_{j,m}$ the state covariance. With $\Delta\mathbf a=\mathbf a-\hat{\mathbf a}_{m-1}$, the expansion is given by (38).

$$
\begin{aligned}
Q_m(\mathbf a)
&\approx Q_m(\hat{\mathbf a}_{m-1})
+g_m^\top\Delta\mathbf a
+\tfrac12\Delta\mathbf a^\top J_m\Delta\mathbf a,\\
g_m&=\nabla Q_m(\hat{\mathbf a}_{m-1}),
\qquad
J_m=\nabla^2Q_m(\hat{\mathbf a}_{m-1}).
\end{aligned}
\tag{38}
$$

Equation (39) gives the logarithm of the new density.

$$
\ln W_m(\mathbf a)
\approx\mathrm{const}
-\tfrac12\Delta\mathbf a^\top(K_{m-1}^{-1}-J_m)\Delta\mathbf a
+g_m^\top\Delta\mathbf a.
\tag{39}
$$

Completing the square gives the update in (40).

$$
\boxed{
K_m=(K_{m-1}^{-1}-J_m)^{-1},
\qquad
\hat{\mathbf a}_m
=\hat{\mathbf a}_{m-1}+K_mg_m.
}
\tag{40}
$$

Equation (41) also gives an approximation to the normalizing integral over the parameters.

$$
\boxed{
\int D_m(\mathbf a)W_{m-1}(\mathbf a)\,d\mathbf a
\approx
D_m(\hat{\mathbf a}_{m-1})
\sqrt{\frac{|K_m|}{|K_{m-1}|}}
\exp\!\left(\tfrac12g_m^\top K_mg_m\right).
}
\tag{41}
$$

This local approximation extends the integral over $\mathbb R^2$. It assumes that the density is concentrated inside the admissible region and that $K_{m-1}^{-1}-J_m$ is positive definite. If that condition fails or the step is too large, find a suitable interior maximum of the full log-density and estimate the curvature there. Widely separated frequency peaks exceed what a single Gaussian density can represent.

### Likelihood derivatives

The derivatives can be computed directly using (42).

$$
g_m=\frac{\nabla D_m}{D_m},
\qquad
J_m=
\frac{\nabla^2D_m}{D_m}
-\frac{(\nabla D_m)(\nabla D_m)^\top}{D_m^2},
\qquad \mathbf a=\hat{\mathbf a}_{m-1}.
\tag{42}
$$

For a more stable calculation, work with the individual positive mixture terms defined in (43).

$$
\begin{aligned}
\chi_{j,C}&=\pi_{jj,m}\alpha_{j,m-1}\ell_{j,m}^C,\qquad
\chi_{j,N}=e_{j,m}\ell_{j,m}^N,\qquad
\chi_3=U_{3,m},\\
D_m&=\sum_\nu\chi_\nu,\qquad
\gamma_\nu=\chi_\nu/D_m,\qquad
r_\nu=\nabla\ln\chi_\nu,\qquad
T_\nu=\nabla^2\ln\chi_\nu.
\end{aligned}
\tag{43}
$$

Exclude zero terms and compute the derivatives using (44).

$$
\boxed{
g_m=\sum_\nu\gamma_\nu r_\nu,
\qquad
J_m=\sum_\nu\gamma_\nu(T_\nu+r_\nu r_\nu^\top)-g_mg_m^\top.
}
\tag{44}
$$

For a single Gaussian likelihood, set $\mu=H\hat Z^-$, $S=R+HP^-H^\top$, and $\varepsilon=y_m-\mu$. The indices $k,l$ denote derivatives with respect to $a_k,a_l$.

$$
\frac{\partial\ln\ell}{\partial a_k}
=\frac{\varepsilon}{S}\mu_k
+\frac12\left(\frac{\varepsilon^2}{S^2}-\frac1S\right)S_k,
\tag{45}
$$

$$
\begin{aligned}
\frac{\partial^2\ln\ell}{\partial a_k\partial a_l}
={}&-\frac{\mu_k\mu_l}{S}
-\frac{\varepsilon}{S^2}(\mu_kS_l+\mu_lS_k)\\
&+\frac12\left(\frac1{S^2}-\frac{2\varepsilon^2}{S^3}\right)S_kS_l\\
&+\frac{\varepsilon}{S}\mu_{kl}
+\frac12\left(\frac{\varepsilon^2}{S^2}-\frac1S\right)S_{kl}.
\end{aligned}
\tag{46}
$$

For the restart branch, $\mu$ and $S$ are independent of the parameters, so the direct derivatives of $\ln\ell^N$ are zero. The quantities $e_{j,m}$ and $\alpha_{j,m-1}$ and the conditional moments of the continuation branch depend on the parameters through past observations.

A local recursive implementation retains the value, gradient, and Hessian of each scalar component of $\alpha_j,\hat Z_j,P_j$. When the expansion center is shifted by $\Delta=\hat{\mathbf a}_m-\hat{\mathbf a}_{m-1}$, use (47).

$$
\begin{aligned}
f(\mathbf a)&\approx f_0+g_f^\top(\mathbf a-\hat{\mathbf a}_{m-1})
+\tfrac12(\mathbf a-\hat{\mathbf a}_{m-1})^\top J_f(\mathbf a-\hat{\mathbf a}_{m-1}),\\
f_0^{\mathrm{new}}&=f_0+g_f^\top\Delta+\tfrac12\Delta^\top J_f\Delta,\\
g_f^{\mathrm{new}}&=g_f+J_f\Delta,\qquad J_f^{\mathrm{new}}=J_f.
\end{aligned}
\tag{47}
$$

This is a local second-order expansion. Holding all past filter quantities fixed when differentiating $D_m$ introduces an additional rolling approximation.

## 8. Mode decisions, frequency estimates, and phase correction

Marginalize over the parameters to obtain the mode probabilities.

$$
P(\lambda_m=\theta_j\mid\mathbf y_m)
=\int_{\mathcal A}
W_m(\mathbf a)\alpha_{j,m}(\mathbf a)\,d\mathbf a.
\tag{48}
$$

The local expansion about $\hat{\mathbf a}_m$ gives (49).

$$
P(\lambda_m=\theta_j\mid\mathbf y_m)
\approx
\alpha_{j,m}(\hat{\mathbf a}_m)
+\tfrac12\operatorname{tr}\!\left[
K_m\nabla^2\alpha_{j,m}(\hat{\mathbf a}_m)
\right].
\tag{49}
$$

For a sufficiently narrow density, the simpler plug-in estimate $\alpha_{j,m}(\hat{\mathbf a}_m)$ may be used. A broad density calls for more complete integration so the error of the local probability expansion stays controlled.

Equation (50) gives the point estimates of the frequencies.

$$
\hat f_{j,m}
=\frac{f_s}{2\pi}\arccos\!\left(\frac{\hat a_{j,m}}{2}\right).
\tag{50}
$$

A filter branch corrects the state using the observation residual.

$$
\hat Z_m=F(a_j)\hat Z_{m-1}
+G_m\left(y_m-HF(a_j)\hat Z_{m-1}\right).
\tag{51}
$$

Thus the estimated phase can change after initialization with a fixed mean. The two state components contain phase and amplitude information.

$$
s_m=A\cos\varphi_m,
\qquad
\frac{s_{m-1}-(a_j/2)s_m}{\sqrt{1-a_j^2/4}}
=A\sin\varphi_m.
\tag{52}
$$

For known $a_j$, the pair $(F,H)$ is observable because the matrix with rows $H$ and $HF$ has determinant $-1$. Nonzero initial uncertainty allows the measurements to correct the state without a separate phase variable.

The Gaussian state distribution is a working model of uncertainty that allows the physical amplitude to vary. A real test signal can have a known, constant amplitude. Enforcing that amplitude exactly in the prior would require a phase prior on the corresponding state-space curve. The model here uses a fixed mean and nonzero covariance, both independent of frequency.

## 9. Order of computation for Python

Initialize $R$, the transition matrix $\Pi$, the fixed $Z_{\star,j},P_{0,j}$, the initial mode probabilities, and the frequency parameter estimates $\hat{\mathbf a}_0$ with covariance $K_0$. To label the two tones unambiguously, use distinct frequency hypotheses or a frequency ordering convention.

Process each sample in this order.

1. Save the conditional filter data from step $m-1$.
2. For each tone, form the continuation branch (23) and the independent restart branch (24).
3. Compute the likelihoods (27), $U_{j,m}$ and $D_m$ from (33), and any required derivatives.
4. Update the frequency distribution using (36) or apply the local Gaussian approximation (37)–(47).
5. Update the branch states using (29), then compute their weights (34) and merged moments (35).
6. Obtain the probabilities of the physical bits and silence from (48), using the local approximation if needed.
7. At the next mode change, initialize the new segment's mean and covariance and carry forward the accumulated frequency information.

If the parameter point changes while processing a sample, recompute the conditional update from the saved filter data at step $m-1$. This way the current observation contributes only once.

In the exact functional formulation, the state, mode, and parameter steps are all parts of one joint Bayesian update. A compact numerical implementation also uses Gaussian mixture moment matching and a local representation of the frequency dependence. With unknown frequencies and short segments, check the acquisition time. Global convergence from arbitrary initial hypotheses is unguaranteed with a single Gaussian approximation.

## Grid-based signal moments

This section follows the signal moments derivation in the expanded
Gaussian-reset notes. Let $\rho_{k,m}$ be the posterior probability mass
at parameter grid point $\mathbf a^{(k)}$. By the factorization in (31),
the joint mass of grid point $k$ and mode $j$ is
$r_{k,j,m}=\rho_{k,m}\alpha_{j,m}(\mathbf a^{(k)})$.
These masses sum to one over all grid points and all three modes.
In `estimate()`, `joint_mode` holds this value for each tone.

For a tone, the clean signal is $s_m=HZ_m$. Given $k,j$, its mean is
$H\hat Z_{j,m}$ and its second moment is
$HP_{j,m}H^\top+(H\hat Z_{j,m})^2$ by the identity
$\mathbb E[X^2]=\operatorname{Var}(X)+(\mathbb E X)^2$.
In silence the clean signal is zero, so both moments are zero regardless
of observation noise.

The law of total expectation gives the signal moments by weighting each
conditional moment with its joint mass and summing over modes and
parameters. This is the same marginalization principle used in (35) and (48).

$$
\begin{aligned}
M_{1,m}:=\mathbb E[s_m\mid\mathbf y_m]
&\approx\sum_k\sum_{j=1}^2r_{k,j,m}\,H\hat Z_{j,m}(\mathbf a^{(k)}),\\
M_{2,m}:=\mathbb E[s_m^2\mid\mathbf y_m]
&\approx\sum_k\sum_{j=1}^2r_{k,j,m}\left[
HP_{j,m}(\mathbf a^{(k)})H^\top
+(H\hat Z_{j,m}(\mathbf a^{(k)}))^2\right].
\end{aligned}
\tag{B.3}
$$

The sums in (B.3) are exact for the discrete grid distribution. The
approximation signs account for replacing the continuous parameter
distribution with a grid and for the approximations used in the
conditional state distributions. Since $H=(1,0)$, $H\hat Z$ selects the
first component of the mean and $HPH^\top=P_{00}$.

```python
signal_mean = np.sum(joint_mode[:, :2] * self.means[..., 0])
signal_second = np.sum(joint_mode[:, :2] * (
    self.covariances[..., 0] + self.means[..., 0]**2))
```

In the Python reference, `self.covariances[..., 0]` stores $P_{00}$.
The slice `:2` selects the two tones. The detector outputs `signal_mean` as
the filtered sample and uses the second moment to compute its uncertainty.

$$
\operatorname{Var}(s_m\mid\mathbf y_m)=M_{2,m}-M_{1,m}^2,
\qquad \sigma_{s,m}=\sqrt{M_{2,m}-M_{1,m}^2}.
\tag{B.4}
$$

The code clamps negative roundoff in the variance to zero before taking
the square root. Equation (B.4) gives the
posterior variance of the current clean sample after averaging over
modes and parameters. It includes the conditional state uncertainty and
the spread of the conditional means. The next filtering step uses the
stored conditional means $\hat Z_{j,m}(\mathbf a)$ and covariances
$P_{j,m}(\mathbf a)$ to form the predictions in (23) and (24).
