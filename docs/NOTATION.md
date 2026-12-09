# Course notation

This document records the conventions used across lectures, proofs, exercises, and widgets. A local passage may introduce a temporary symbol, but it must define it and avoid colliding with a course-wide convention.

## Spaces and linear algebra

| Symbol | Meaning | Convention |
|---|---|---|
| \(\mathbb{R}^n\) | Real vector space of dimension \(n\) | Vectors are columns. |
| \(\mathbb{R}^{m\times n}\) | Real \(m\)-by-\(n\) matrices | \(A x\) is defined for \(A\in\mathbb{R}^{m\times n}\), \(x\in\mathbb{R}^n\). |
| \(\mathbb{S}^n\) | Symmetric \(n\)-by-\(n\) matrices | PSD and PD orders are used only for symmetric matrices. |
| \(\mathbb{S}^n_+\), \(\mathbb{S}^n_{++}\) | Positive semidefinite and positive definite cones | \(X\succeq0\), \(X\succ0\). |
| \(A^\top\), \(A^\dagger\) | Transpose, Moore–Penrose pseudoinverse | Use \(A^\dagger\) when an inverse is not justified. |
| \(\mathcal{R}(A)\), \(\mathcal{N}(A)\) | Range and null space | \(\mathcal{N}(A^\top)\) is the left null space. |
| \(\operatorname{rank}(A)\), \(\operatorname{tr}(A)\), \(\det(A)\) | Rank, trace, determinant | |
| \(\lambda_i(A)\), \(\sigma_i(A)\) | Eigenvalues, singular values | State the ordering and multiplicities when they matter. |
| \(\kappa(A)\) | Matrix condition number | For full column rank, the 2-norm condition number is \(\sigma_{\max}(A)/\sigma_{\min}(A)\). |
| \(\langle x,y\rangle=x^\top y\) | Euclidean inner product | For matrices, the Frobenius inner product is \(\langle X,Y\rangle=\operatorname{tr}(X^\top Y)\). |
| \(\|x\|\), \(\|x\|_1\), \(\|x\|_\infty\), \(\|x\|_p\) | Vector norms | Unsubscripted \(\|\cdot\|\) means the Euclidean norm unless stated otherwise. |
| \(\|A\|_2\), \(\|A\|_F\), \(\|A\|_*\) | Spectral, Frobenius, and nuclear norms | |
| \(I\), \(\mathbf{1}\), \(e_i\) | Identity, all-ones vector, standard basis vector | |
| \(A\succeq B\) | PSD order | Means \(A-B\succeq0\). |
| \(x\preceq_K y\) | Generalized inequality induced by cone \(K\) | Means \(y-x\in K\). Plain \(\le\) is componentwise for vectors. |

## Convex sets and functions

| Symbol | Meaning |
|---|---|
| \(\operatorname{aff}(C)\), \(\operatorname{conv}(C)\), \(\operatorname{cone}(C)\) | Affine, convex, and conic hulls. |
| \(\operatorname{int}(C)\), \(\operatorname{relint}(C)\), \(\operatorname{cl}(C)\), \(\operatorname{bd}(C)\) | Interior, relative interior, closure, and boundary. |
| \(\mathcal{B}(x_c,r)\) | Euclidean ball with center \(x_c\) and radius \(r\). |
| \(\mathcal{E}=\{x_c+Au:\|u\|\le1\}\) | Ellipsoid parameterization. State rank or positive-definiteness assumptions when using an inverse shape matrix. |
| \(\mathcal{P}=\{x:Ax\le b\}\) | Polyhedron. |
| \(\mathcal{Q}=\{(x,t)\in\mathbb{R}^n\times\mathbb{R}:\|x\|_2\le t\}\) | Second-order (Lorentz) cone. |
| \(K^*=\{y:\langle x,y\rangle\ge0\;\forall x\in K\}\) | Dual cone. |
| \(P_C(x)\) | Euclidean projection onto a nonempty closed convex set \(C\). |
| \(\operatorname{dist}(x,C)\) | Distance from \(x\) to \(C\). |
| \(I_C(x)\) | Convex indicator: zero on \(C\), \(+\infty\) outside. |
| \(\operatorname{dom} f\), \(\operatorname{epi} f\) | Domain and epigraph of \(f\). |
| \(\nabla f(x)\), \(\nabla^2 f(x)\) | Gradient and Hessian, when they exist. The gradient is a column vector. |
| \(\partial f(x)\) | Subdifferential; its elements are subgradients. |
| \(f^*(y)=\sup_x(y^\top x-f(x))\) | Fenchel conjugate. |
| \(\operatorname{lse}(x)=\log\sum_i e^{x_i}\) | Log-sum-exp. |

## Standard optimization and duality convention

The default problem is a minimization:

\[
\begin{array}{ll}
\text{minimize} & f_0(x)\\
\text{subject to} & f_i(x)\le0,\quad i=1,\ldots,m,\\
& h_j(x)=0,\quad j=1,\ldots,p.
\end{array}
\]

The Lagrangian convention is

\[
L(x,\lambda,\nu)=f_0(x)+\sum_{i=1}^{m}\lambda_i f_i(x)+\sum_{j=1}^{p}\nu_j h_j(x),
\qquad \lambda\succeq0,\quad \nu\in\mathbb{R}^{p}.
\]

The dual function is \(g(\lambda,\nu)=\inf_x L(x,\lambda,\nu)\). It is concave, and weak duality gives \(d^\star\le p^\star\). Equality multipliers are unrestricted in sign. Complementary slackness is \(\lambda_i f_i(x^\star)=0\).

The KKT stationarity equation, when differentiability is available, is

\[
\nabla f_0(x^\star)+\sum_i\lambda_i^\star\nabla f_i(x^\star)+\sum_j\nu_j^\star\nabla h_j(x^\star)=0.
\]

KKT conditions are necessary under a suitable constraint qualification. For a differentiable convex problem, a feasible point and multipliers satisfying KKT are sufficient for global optimality. Do not present KKT as necessary for every constrained problem.

## Calculus layout

For \(f:\mathbb{R}^n\to\mathbb{R}\), \(\nabla f(x)\in\mathbb{R}^n\) is a column. For \(F:\mathbb{R}^n\to\mathbb{R}^m\), the Jacobian \(DF(x)\in\mathbb{R}^{m\times n}\) has rows \(\nabla F_i(x)^\top\).

Useful identities:

\[
\nabla(a^\top x)=a,\qquad
\nabla(x^\top A x)=(A+A^\top)x,
\]

and, for symmetric \(A\),

\[
\nabla(x^\top A x)=2Ax,\qquad
\nabla^2(x^\top A x)=2A.
\]

For \(X\succ0\), \(\nabla_X(-\log\det X)=-X^{-1}\). State the variable space and inner product when taking matrix derivatives.

## Algorithm and stochastic notation

| Symbol | Meaning |
|---|---|
| \(x^{(k)}\) | Iterate at iteration \(k\); subscripts usually denote vector components. |
| \(\Delta x\) | Search direction; \(\Delta x_{\rm nt}\) denotes a Newton direction. |
| \(s\) | Line-search step size. In Lecture 15, \(s\) is the step size and \(t\) is the barrier parameter. |
| \(\alpha\), \(\beta\) | Armijo and backtracking parameters, when used in that context. |
| \(\eta_t\) | Stochastic or online step size at time \(t\), as defined locally. |
| \(g_t\) | Stochastic gradient or gradient estimate at time \(t\), as defined by the oracle model. |
| \(R_T\) | Cumulative regret through time \(T\). |
| \(m_{\rm sc}\), \(L\) | Strong-convexity and smoothness constants in the function-analysis context. |
| \(\lambda(x)\) | Newton decrement; state whether the squared or unsquared form is used. |
| \(\mu\) | Barrier growth factor in Lecture 15; use a different symbol for a mean in the same passage. |

## Reserved symbols and disambiguation

- \(\lambda_i(A)\) denotes an eigenvalue. \(\lambda\) without a matrix argument usually denotes a dual multiplier in duality material.
- \(t\) may be an epigraph variable or the barrier parameter. State its role locally; Lecture 15 uses \(t\) for the barrier parameter and \(s\) for the step size.
- \(m\) may count inequality constraints or denote a strong-convexity constant. Make the meaning explicit whenever both are nearby.
- \(P\) may denote a projection matrix or an ellipsoid shape matrix. Define it locally.
- \(\mu\) may denote a barrier growth factor or a statistical mean. Do not use both meanings in the same derivation.
- In code, use names such as `lam`, `nu`, `grad_f0`, `hess_f`, `x_star`, `p_star`, and `d_star`. Avoid ambiguous names such as `tmp` or `val` for mathematical quantities.
