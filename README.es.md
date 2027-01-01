# voice-study-desk

**Una pizarra para Claude Code: te explica la duda paso a paso junto a tus apuntes y luego te pregunta.**

[English](README.md) · **Español**

<img src="docs/desk.gif" alt="La mesa de estudio: a la izquierda, una hoja numerada; a la derecha, los apuntes del mismo apartado" width="860">

<sub>La página real, con el ejemplo inventado de este repositorio. <a href="docs/desk.mp4"><b>Verlo con sonido</b></a> (en inglés). Las dos voces son generadas por IA y siguen un guion: no es una llamada grabada.</sub>

Un chat contesta una duda con un muro de texto. Una [llamada de voz](https://claude.com/changelog/voice-conversations-in-claude-code) te lee fórmulas que no ves. Con esta skill preguntas, sobre teoría o sobre un problema, y Claude mira los
apuntes de tu proyecto, pone los pasos en una pizarra y abre tus apuntes al lado. Si te pierdes, dices «línea 3» y te explica la línea 3.

Funciona en el chat y en llamada. La skill es gratis; necesitas Claude Code.

- **Pizarra:** los pasos en líneas numeradas y, si ayuda, un dibujo encima: un diagrama p-V, un circuito, unos vectores.
- **Tus apuntes al lado:** un Markdown con fórmulas, tablas e imágenes, abierto en el apartado que toca.
- **Claude puede cambiarla durante la llamada:** otra hoja o un salto a otro apartado. Un botón esconde los apuntes cuando te pregunta.
- **Una pregunta al final, para ti.** Claude tiene orden de esperar tu respuesta. Si le pides la solución, te la enseña: es una instrucción, no un candado.
- **Una nota al colgar,** que escribe Claude desde la transcripción: hasta dónde has llegado, tu explicación y tus dudas.

## Cómo empezar

Hace falta la pestaña Code de [Claude Desktop](https://claude.com/download) y Python 3.9 o posterior. No hay que descargar nada más.

1. **Abre** en Claude Code la carpeta de tus apuntes, en Markdown (`.md`). Si los tienes en PDF, pide antes a Claude que pase un tema y revísalo.
2. **Pega** estas dos líneas, una cada vez:

   ```
   /plugin marketplace add RicardoeeE/voice-study-desk
   /plugin install voice-study-desk@voice-study-desk
   ```

3. **Pregunta** tu duda tal cual: «no entiendo por qué el trabajo a temperatura constante lleva un logaritmo. Ponlo en la pizarra».
4. **Abre** el enlace que te da. Desde ahí cambia sola.
5. Si te pierdes, **di la línea:** «me pierdo en la línea 3».

**Hablando,** como en el vídeo: pide una llamada sobre tu duda y pulsa **Talk to Claude** cuando la página esté lista (beta, en planes de pago).

**¿Qué modelo?** Con una sola prueba de cada uno: Sonnet con esfuerzo bajo o medio dio la pizarra más clara; Opus explicó más a fondo, pero con demasiado texto; Haiku acertó, sin dibujo.

**No solo para estudiar:** [organizar el día](example/plan-a-day), [qué nevera comprar](example/what-to-buy) o [si cabe un sofá](example/will-it-fit). La skill está en inglés, pero habla en tu idioma.

## De dónde sale

Estudio Ingeniería Mecánica; es la versión pública de lo que uso para ecuaciones diferenciales y álgebra. Las reglas salen de mis llamadas. También estoy perfilando un modelo para hacer los apuntes, siempre con la misma forma: idea, fórmula,
por qué, método y fallo típico. [El ejemplo](example/notes.md) lo sigue. Los tuyos pueden tener la forma que quieras.

**Lo que dicen los estudios:** [oír al tutor enseña lo mismo que leerlo](https://arxiv.org/abs/2609.23958), aunque los alumnos acaban prefiriendo la voz; lo que cuenta es cómo enseña. Las demás fuentes, a favor y en contra, están en el README en inglés.

**Está empezando y no he medido si se aprende más o más rápido.** El resto de límites y la privacidad están en el [README en inglés](README.md).

Licencia MIT; fórmulas con [KaTeX](https://katex.org) (MIT). Sin relación con Anthropic.
