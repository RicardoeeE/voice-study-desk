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

## Probarla

Hace falta Python 3.9 o posterior y la pestaña Code de Claude Desktop, con conversaciones de voz (beta, en planes de pago). La sesión, local y no en la nube. En Claude Code:

```
/plugin marketplace add RicardoeeE/voice-study-desk
/plugin install voice-study-desk@voice-study-desk
```

Después, en el proyecto de tus apuntes: «prepárame una llamada del apartado 1.2». Se ve en el navegador, en otra pantalla o al lado del chat, y también dentro de la app de Claude.
La skill está escrita en inglés, pero habla en tu idioma.

## De dónde sale

Estudio Ingeniería Mecánica; es la versión pública de lo que uso para ecuaciones diferenciales y álgebra. Las reglas salen de mis llamadas. También estoy perfilando un modelo para hacer los apuntes, siempre con la misma forma: idea, fórmula,
por qué, método y fallo típico. [El ejemplo](example/notes.md) lo sigue. Los tuyos pueden tener la forma que quieras.

**Lo que dicen los estudios:** [oír al tutor enseña lo mismo que leerlo](https://arxiv.org/abs/2609.23958), aunque los alumnos acaban prefiriendo la voz; lo que cuenta es cómo enseña. Las demás fuentes, a favor y en contra, están en el README en inglés.

**Está empezando y no he medido si se aprende más o más rápido.** El resto de límites y la privacidad están en el [README en inglés](README.md).

Licencia MIT; fórmulas con [KaTeX](https://katex.org) (MIT). Sin relación con Anthropic.
