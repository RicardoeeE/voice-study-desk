# Ideal gas

Made-up notes for the example.

## 2 Work in a closed system

### 2.1 Constant temperature

**Idea.** The gas pushes the piston while heat comes in, so its temperature does not change. The pressure falls as the volume grows.

**Formula.**

$$W = \int_{V_1}^{V_2} p\,dV = p_1 V_1 \ln\dfrac{V_2}{V_1}$$

**Why.** With $T$ constant, $pV$ is always the same number, so $p = p_1 V_1 / V$. The integral of $1/V$ is the logarithm.

**Method.**

1. Check that it is an ideal gas and that $T$ does not change.
2. Write $p_1 V_1$ in joules: $1\ \text{kPa} \cdot 1\ \text{L} = 1\ \text{J}$.
3. Use the ratio of volumes, never their difference.

**Typical mistake.** Using $W = p\,\Delta V$, which is only for constant pressure.
