# First-order equations

Made-up notes for the example, in the shape I use for mine: idea, formula, why, method and the typical mistake.

## 1 Equations that turn into others

### 1.1 Linear

**Idea.** $y$ and $y^{\prime}$ only appear multiplied by functions of $x$: no powers and no products of the two. Multiplying by the right factor turns the left side into the derivative of a product.

**Formula.** With $p(x)$ next to $y$ and $q(x)$ on the right:

$$y^{\prime} + p(x)\,y = q(x) \qquad \mu = e^{\int p\,dx} \qquad \mu y = \int \mu q\,dx + C$$

**Typical mistake.** Forgetting to divide $C$ by $\mu$ at the end.

### 1.2 Bernoulli

**Idea.** It looks linear, but there is a power of $y$ on the right. Divide by that power, give a name to what is left, and it becomes linear.

**Formula.**

$$y^{\prime} + p(x)\,y = q(x)\,y^{n} \qquad u = y^{1-n} \qquad n \neq 0,\ 1$$

**Why.** Differentiating $u$ gives $u^{\prime} = (1-n)\,y^{-n}\,y^{\prime}$, which is the other term that appears when you divide by $y^{n}$.

**Method.**

1. Read $n$ on the right side.
2. Divide **everything** by $y^{n}$.
3. Call $u = y^{1-n}$ and replace both terms.
4. Solve the linear equation in $u$, as in 1.1.
5. Go back to $y$.

| Step | With $n = 2$ |
|---|---|
| Divide | by $y^{2}$ |
| New name | $u = 1/y$ |
| Lost on the way | $y = 0$ |

**Typical mistake.** Using $u = y^{n}$, or forgetting $y = 0$, which disappears when you divide.
