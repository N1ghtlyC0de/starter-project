# Especificación 001 — Triaje multi-interfaz (HTTP y CLI)

## Objetivo
Exponer el motor de triaje para su consumo inmediato desde la web y desde la terminal,
sin persistencia. Toda clasificación invoca el mismo caso de uso compartido, de modo
que el resultado sea idéntico en ambos canales.

## Contrato HTTP
- Operación: `POST /api/v1/incidents/triage`.
- Cuerpo: exactamente un identificador de incidente y el texto del reporte. Ambos son obligatorios; no se aceptan otros campos.
- Respuesta correcta: `200 OK` con el resultado del triaje directamente en el cuerpo: identificador del incidente, severidad, componente, equipo recomendado, clave de duplicados, justificación y ratio de consistencia.
- Entrada inválida: si el identificador o el texto están vacíos o contienen solo espacios, la respuesta es `422 Unprocessable Entity`.

## Contrato CLI
- Comando: `triage --incident-id ... --raw-text ...`.
- Salida correcta: el resultado del triaje en JSON por salida estándar y código de salida `0`.
- Entrada inválida: si el identificador o el texto están vacíos o contienen solo espacios, se informa del error y se devuelve código de salida `1`.

## Escenarios (BDD)

### Escenario 1 — Caída crítica de pagos por HTTP 502
- **Dado** que el servicio de triaje está disponible para consumo HTTP,
- **cuando** se envía el reporte completo: *«URGENTE: El gateway de pagos devuelve HTTP 502 Bad Gateway en todas las transacciones con tarjeta de crédito desde hace 12 minutos. Ningún comercio puede cobrar.»*,
- **entonces** la respuesta es `200 OK` con severidad `P0`, componente `payments-gateway`, equipo recomendado `Backend-Core` y clave de duplicados `payments-gateway:http-502`.

> Nota: un reporte que menciona `502` y pagos pero sin señal de indisponibilidad global no es `P0`; cae al valor por defecto `P3` (`reporting-api`, `Platform-SRE`).

### Escenario 2 — Cuenta individual bloqueada sin falso positivo de urgencia
- **Dado** que el servicio de triaje evalúa el impacto real por encima de palabras de prisa,
- **cuando** se envía el reporte de una cuenta individual bloqueada que menciona la palabra «hoy»,
- **entonces** la respuesta es `200 OK` con severidad `P2` y equipo recomendado `Security-IAM`, sin clasificarlo erróneamente como `P0`.

### Escenario 3 — Entradas vacías o con solo espacios
- **Dado** que el servicio de triaje valida que los datos de entrada no estén vacíos,
- **cuando** se envía un texto de reporte con solo espacios (`"   "`) o un identificador de incidente vacío (`""`),
- **entonces** la respuesta es `422 Unprocessable Entity` y no se realiza ninguna clasificación.

### Escenario 4 — Paridad de resultados entre CLI y HTTP
- **Dado** que la terminal puede consumir el mismo caso de uso compartido que la web,
- **cuando** se ejecuta `triage --incident-id INC-1001 --raw-text "URGENTE: El gateway de pagos devuelve HTTP 502 Bad Gateway en todas las transacciones con tarjeta de crédito desde hace 12 minutos. Ningún comercio puede cobrar."`,
- **entonces** la salida es JSON válido con severidad `P0` y equipo recomendado `Backend-Core`, y el código de salida es `0`;
- **y cuando** se ejecuta el comando con el identificador o el texto vacíos,
- **entonces** se informa del error y el código de salida es `1`.
