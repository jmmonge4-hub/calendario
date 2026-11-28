# Contexto de la app "Mi Calendario" (PWA)

- Repositorio: https://github.com/jmmonge4-hub/calendario
- App publicada: https://jmmonge4-hub.github.io/calendario/

Calendario personal instalable (ordenador y móvil), en JavaScript puro sin framework ni build, con estilo parecido a la app Shifter. Se sirve por HTTPS desde GitHub Pages y funciona sin conexión.

## Archivos principales
- `index.html`: estructura de la página.
- `app.js` (unas 600 líneas): toda la lógica. Pinta el mes, gestiona colores y notas, sincroniza con Firestore y lee las guardias.
- `style.css`: estilos. Vista de móvil con celdas grandes y deslizamiento del dedo.
- `config.js`: configuración (`window.CAL_CONFIG`) con Firebase, la colección de datos y los datos de la planificación.
- `sw.js`: service worker para la caché sin conexión. Su variable CACHE se sube junto con `APP_VERSION` de `app.js` (ahora v28).
- `manifest.json` e `icons/`: instalación como PWA.
- `personal.json`: copia de los datos pintados (incluye la importación inicial desde Shifter).
- `.github/generar_ics.py` y `.github/workflows/calendario-ics.yml`: cada 6 horas generan `calendario.ics` para suscribir Google Calendar.
- `.github/aviso_diario.py` y `.github/workflows/aviso-diario.yml`: aviso diario automático.

## Funcionamiento
- Se abre en el mes actual. « ‹ › » cambian año y mes; "Hoy" vuelve al actual.
- Se elige una categoría y se tocan los días para pintarlos. Tocar el mismo color otra vez lo quita. Hay "✎ Nota" y "⌫ Borrar".
- Categorías: Guardia (G, rojo), Consulta (C, azul), Vacaciones (V, verde), Ocio (OC), Curso/Formación (F), Festivo (FE), Otro (O).
- Una bombilla junto al mes indica la conexión: verde sincronizado, rojo no.

## Datos y sincronización
- Datos personales en Firestore, colección `calendario_personal`, un documento por mes (p. ej. `2026-10`) con un mapa de días `{c: categoría, n: nota, t: hora del cambio}`.
- También en localStorage como caché. Al unir gana el cambio más reciente por día. Borrar deja una entrada vacía con su hora para que no resucite.
- Proyecto Firebase: `padel-gestor` (el mismo de la app de trabajo). Autenticación: "none".
- Lectura de guardias, SOLO LECTURA: documento `villarramiel/turnos_guardias`, filtrando al trabajador "Juan Manuel". De ahí salen guardias, permisos (se muestran como Vacaciones) y festivos. NUNCA escribir en ese documento.

## Limitaciones conocidas
- La red de trabajo (Sacyl) bloquea Firestore, GitHub Pages y Netlify.
- Vistas previas en `movil-*.png` y `pc-*.png`.
