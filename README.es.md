# voice-tutor

**Una skill de Claude Code que te enseña hablando, con una pizarra en pantalla.**

[English](README.md) · **Español**

<img src="docs/demo.gif" alt="Recreación de una llamada: la hoja numerada a la izquierda y la conversación a la derecha" width="860">

<sub>Recreación con el ejemplo de este repositorio. En una llamada real se oye. <a href="docs/demo.mp4">Vídeo en MP4</a>.</sub>

Claude Code ya permite [conversar por voz](https://claude.com/changelog/voice-conversations-in-claude-code). Intenté estudiar así y me perdía: leía las fórmulas en alto,
hablaba demasiado y se contestaba sus propias preguntas. Esta skill son las reglas que salieron de esas llamadas.

1. **Una hoja, no diapositivas:** el desarrollo entero en 7 a 10 líneas numeradas.
2. **Un guion corto para la voz:** 45 palabras como mucho, y se para.
3. **Te pide que uses la idea en un caso nuevo,** con tus palabras. Claude tiene orden de no poner la respuesta ni en la hoja ni en el guion.
4. **La pizarra cambia mientras habláis:** abres una página en el navegador y se actualiza sola.
5. **Apunta lo que has entendido,** con tus palabras y desde la transcripción.

## Probarla

Hace falta Python 3.9 o posterior y la pestaña Code de Claude Desktop, con conversaciones de voz: una beta incluida en los planes de pago.
Usa una sesión local, no en la nube, porque la pizarra es un fichero de tu ordenador. En Claude Code:

```
/plugin marketplace add RicardoeeE/voice-tutor
/plugin install voice-tutor@voice-tutor
```

Después, en el proyecto donde tengas tus apuntes: «prepárame una llamada sobre las ecuaciones de Bernoulli». Abre el enlace, comprueba que ves la hoja y pulsa **Talk to Claude**.
La skill está en inglés, pero habla en tu idioma.

**Es experimental.** Las reglas salen de las llamadas de un solo estudiante y no he medido si se aprende más. El resto de límites, la privacidad y el ejemplo completo están en el [README en inglés](README.md).

Licencia MIT. Sin relación con Anthropic.
