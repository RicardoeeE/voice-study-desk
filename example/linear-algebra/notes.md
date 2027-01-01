# Matrices

Made-up notes for the example.

## 4 Eigenvalues

### 4.1 Vectors that do not turn

**Idea.** A matrix moves almost every vector to another direction. A few only stretch or shrink: those are its eigenvectors.

**Formula.**

$$A = \begin{pmatrix} 2 & 1 \\ 1 & 2 \end{pmatrix} \qquad A\,v = \lambda\,v \qquad \det(A - \lambda I) = 0$$

**Why.** $(A - \lambda I)\,v = 0$ with $v \neq 0$ means that $A - \lambda I$ has no inverse, so its determinant is zero.

**Method.**

1. Solve $\det(A - \lambda I) = 0$.
2. For each $\lambda$, solve $(A - \lambda I)\,v = 0$.
3. Check one of them: multiply $A\,v$.

**Typical mistake.** Giving $v = 0$ as an eigenvector.
