<div align="center">

# Voice Study Desk

**Una pizarra para Claude Code.**<br>
Te explica la duda paso a paso junto a tus apuntes y luego te pregunta.

[English](README.md) · **Español**

<img src="docs/desk.gif" alt="Una duda de termodinámica: la pizarra se llena con un diagrama p-V y pasos numerados, junto a los apuntes" width="860">

<sub><a href="docs/desk.mp4"><b>Verlo con sonido</b></a> (en inglés) · La página real, con ejemplos inventados. Las dos voces son generadas por IA y siguen un guion: no es una llamada grabada.</sub>

</div>

Un chat contesta una duda con un muro de texto, y una llamada te lee fórmulas que no ves. Con esta skill, Claude busca la duda en los apuntes de tu proyecto, pone los pasos en una pizarra y abre tus apuntes al lado.
Si te pierdes, dices «línea 3» y te explica la línea 3.

## Empezar en tres pasos

Hace falta [Claude Code](https://claude.com/download) en un ordenador y [Python](https://www.python.org/downloads/) 3.9 o posterior. Tus apuntes, en Markdown (`.md`), pueden esperar a que hayas visto la demo.

**1. Abre** en Claude Code la carpeta de tus apuntes. Para la demo vale cualquier carpeta.

**2. Pega** estas líneas, una cada vez:

```
/plugin marketplace add RicardoeeE/voice-study-desk
/plugin install voice-study-desk@voice-study-desk
/reload-plugins
```

Si ahí no funciona `/plugin`, usa una terminal: las dos primeras líneas, con `claude plugin` en vez de `/plugin`. Después abre una sesión nueva.

**3. Di** *enséñame la demo*. Claude comprueba Python, te dice si falta y prepara un ejemplo en inglés, con apuntes inventados. Si te pide permiso para ejecutar Python o `desk.py`, dáselo. Después abre el enlace o pégalo en el navegador.

Luego pregunta sobre tus apuntes, tal como te salga:

> No entiendo por qué el trabajo a temperatura constante lleva un logaritmo. Ponlo en la pizarra.

Desde ahí la página cambia sola. Para hacerlo **hablando**, pide una llamada sobre tu duda y pulsa **Talk to Claude** (beta, en planes de pago). La skill está en inglés, pero habla en tu idioma.

## Qué le puedes preguntar

| | |
|---|---|
| <img src="docs/img/thermodynamics.png" alt="Un diagrama p-V y sus pasos" width="400"><br>**Teoría y problemas**<br>[Termodinámica](examples/thermodynamics) · [circuitos](examples/circuits) · [álgebra](examples/linear-algebra) · [ecuaciones diferenciales](examples/differential-equations) | <img src="docs/img/what-to-buy.png" alt="Lo que cuestan dos neveras en diez años" width="400"><br>**Qué comprar**<br>[Dos neveras](examples/what-to-buy) y el año en que la barata deja de serlo |
| <img src="docs/img/plan-a-day.png" alt="Un día en barras de colores" width="400"><br>**Organizar el día**<br>[Tu lista](examples/plan-a-day) en horas, y lo que no cabe | <img src="docs/img/will-it-fit.png" alt="Una habitación a escala con un sofá" width="400"><br>**¿Cabe?**<br>[La habitación a escala](examples/will-it-fit) y el hueco para pasar |

## Qué modelo usar

**Sonnet, con esfuerzo bajo o medio.** Opus, cuando algo no te entre: lo explica más a fondo, pero llena la pizarra de texto. Haiku acierta, sin dibujo. Es una sola prueba de cada uno.

## Lo que hay que saber

- **No he medido si se aprende más,** y de momento solo la uso yo. [Lo que dicen los estudios](docs/research.md), a favor y en contra (en inglés).
- Puede equivocarse, como cualquier explicación.
- La última pregunta es para ti. Si pides la solución, te la enseña: es una instrucción, no un candado.
- Claude lee tus apuntes, como cualquier fichero. La página y los programas no envían nada.
- En una llamada, a la voz se le pide que hable corto y deje las cuentas a la pizarra. [No siempre lo cumple](docs/limits.md).
- Solo Markdown, y solo en el ordenador.
- [Hay otros parecidos](README.md#questions), y casi todos hacen más. Este es pequeño a propósito: una duda, tus apuntes, una página.

[Más preguntas](README.md#questions), [límites](docs/limits.md) y [seguridad](SECURITY.md), en inglés.

<sub>Licencia MIT. Fórmulas con <a href="https://katex.org">KaTeX</a>. Sin relación con Anthropic.</sub>
