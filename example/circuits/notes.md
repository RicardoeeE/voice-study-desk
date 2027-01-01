# Circuits

Made-up notes for the example.

## 3 Groups of resistors

### 3.1 In series

**Idea.** The same current goes through all of them, and the voltage is shared out.

**Formula.**

$$R = R_1 + R_2 \qquad u_2 = \dfrac{R_2}{R_1 + R_2}\,u$$

**Why.** With one current $i$, each resistor takes $u_k = R_k\,i$. The larger one takes more.

**Method.**

1. Check that no branch leaves between them.
2. Add the resistances and get $i = u/R$.
3. Multiply each resistance by $i$, and check that the voltages add up.

**Typical mistake.** Using the voltage divider when a third branch hangs from the middle point.
