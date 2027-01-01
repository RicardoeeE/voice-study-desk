# voice-study-desk

**Claude Code como profe en pantalla: preguntas y te lo explica en una pizarra, con tus apuntes al lado.**

[English](README.md) · **Español**

<img src="docs/desk.gif" alt="La mesa de estudio: a la izquierda, una hoja numerada; a la derecha, los apuntes del mismo apartado" width="860">

<sub>La página real, con el ejemplo inventado de este repositorio. Los subtítulos dicen lo que se oiría; no es una llamada grabada.</sub>

Las [conversaciones por voz de Claude Code](https://claude.com/changelog/voice-conversations-in-claude-code) te dejan preguntar hablando, pero la llamada no enseña tus apuntes ni una pizarra.
Esta skill añade las dos cosas. Cuando te atascas, en teoría o en un problema, Claude mira los apuntes de tu proyecto, escribe los pasos en la pizarra y los repasa contigo línea a línea.

- **Pizarra:** un desarrollo en líneas numeradas, para poder decir «vuelve a la línea 5».
- **Tus apuntes al lado:** un Markdown con fórmulas, tablas e imágenes, abierto en el apartado que toca.
- **Claude puede cambiarla durante la llamada:** otra hoja o un salto a otro apartado. Un botón esconde los apuntes cuando te pregunta.
- **Un guion para la voz:** trozos cortos y una pregunta final que tiene orden de no contestar por ti.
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
