# claudnose

## Goleadores UC (Haxball)

`web/` es una página que lee las recs de Haxball (`.hbr2`) en el navegador y arma la tabla de goleadores, asistencias y promedio de gol del plantel de UC.

- `web/analyzer.js`: reproduce la rec con [node-haxball](https://github.com/wxyz-abcd/node-haxball) (MIT, en `web/vendor/`). Gol = último toque del equipo que anota; asistencia = toque anterior de un compañero distinto; los autogoles van aparte.
- `web/app.js`: subida, revisión (quién es quién, goles, rival, fecha), tabla, partidos y plantel. Guarda en la base de datos del artifact y, si no la hay, en el navegador.

Para probar localmente: `cd web && python3 -m http.server` y abrir `http://localhost:8000`.
