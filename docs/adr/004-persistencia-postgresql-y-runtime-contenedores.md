# ADR-004: Persistencia dual SQLite/PostgreSQL y runtime en contenedores

- **Estado**: Aceptado
- **Fecha**: 2026-12-01
- **Autor(es)**: Equipo de Arquitectura & SRE — IncidentOps
- **Reemplaza a**: Parcialmente `ADR-001` (restricción "solo sqlite3 sin
  dependencias externas")

---

## 1. Contexto y Problema

ADR-001 formalizó SQLite3 de la biblioteca estándar, sin dependencias externas,
como motor único para H001–H003. El roadmap (`docs/ROADMAP.md`) prevé en H004 una
base relacional dedicada y una ejecución reproducible en contenedores con
chequeo real de conectividad operativa.

La decisión estructural es si se conserva un único motor embebido o se incorpora
un motor de base de datos dedicado manteniendo el núcleo determinista y la
intercambiabilidad exigida por ADR-003. Cambiarla después implica alterar la
topología de despliegue, el conjunto de dependencias y la estrategia de
persistencia, por lo que requiere ADR previo.

Restricciones vigentes: `src/domain/` puro; casos de uso en `src/application/`
detrás de `IncidentRepositoryPort` (`typing.Protocol`); sin ORMs pesados;
contratos públicos de triaje y SLA intactos; marcas ISO 8601 en columnas TEXT
para que ambos motores representen igual el tiempo.

---

## 2. Opciones Consideradas

1. **Opción A — Mantener solo SQLite embebido, incluso en un contenedor con
   volumen**:
   - *Ventajas*: Cero dependencias nuevas; un solo adaptador y un solo dialecto
     SQL; respaldo y auditoría triviales de un único archivo; ADR-001 queda
     intacto.
   - *Desventajas*: La base vive dentro del proceso API: no existe servidor de
     datos independiente ni healthcheck real de la base; la concurrencia y el
     crecimiento se limitan al archivo local; no cubre el hito H004 de
     persistencia relacional dedicada.

2. **Opción B — Persistencia dual SQLite/PostgreSQL sin ORM (elegida)**:
   - *Ventajas*: Conserva SQLite por defecto y para desarrollo/pruebas, con el
     mismo determinismo actual; añade PostgreSQL como opción seleccionable por
     `DATABASE_URL` sin tocar dominio ni casos de uso (mismo puerto); `psycopg`
     es un **driver**, no un ORM, así que no contradice la restricción "sin ORMs
     pesados"; las marcas ISO 8601 en TEXT preservan la paridad de representación
     entre motores; habilita la topología api + db con healthcheck real.
   - *Desventajas*: Dos implementaciones del mismo puerto cuya paridad hay que
     verificar; `psycopg[binary]` añade una dependencia externa y su huella
     binaria; los marcadores de parámetro y alguna sintaxis difieren (`?` frente
     a `%s`, `ON CONFLICT`), lo que exige mapeo explícito; el despliegue con
     PostgreSQL requiere contenedor y variables de entorno.

3. **Opción C — PostgreSQL con ORM (SQLAlchemy)**:
   - *Ventajas*: Un solo mapeo para ambos motores y migraciones automatizadas;
     menos SQL manual y portabilidad teórica entre motores.
   - *Desventajas*: Contradice la restricción "sin ORMs pesados" vigente desde
     ADR-001/ADR-003; añade una dependencia amplia y configuración de mapeo;
     acopla la aplicación a un modelo ORM y desplaza la simplicidad del núcleo;
     sobre-ingeniería para un esquema pequeño y estable.

---

## 3. Decisión Arquitectónica

Se adopta la **Opción B**. La persistencia sigue siendo intercambiable tras
`IncidentRepositoryPort`: SQLite3 de la biblioteca estándar continúa siendo el
motor por defecto y de desarrollo, y PostgreSQL se selecciona mediante
`DATABASE_URL` a través del adaptador outbound que usa `psycopg[binary]` como
driver, sin ORM. Los timestamps se almacenan como texto ISO 8601 en ambos
motores para mantener la paridad. La topología de ejecución consta de dos
contenedores orquestados con Docker Compose: `api` y `db` (`postgres:16-alpine`).

```mermaid
graph LR
  subgraph Runtime["Docker Compose"]
    subgraph API["Contenedor api"]
      REST["Adaptador REST"] --> SVC["IncidentService + IncidentRepositoryPort"]
      SVC --> SQ["Adaptador SQLite (stdlib)"]
      SVC --> PGR["Adaptador PostgreSQL (psycopg, driver)"]
    end
    subgraph DB["Contenedor db"]
      PGDB[("postgres:16-alpine")]
    end
    PGR -->|"DATABASE_URL"| PGDB
  end
```

---

## 4. Consecuencias y Trade-offs

- **Positivas**: SQLite sigue sin exigir servicios externos; PostgreSQL ofrece
  un motor dedicado para el runtime contenedor; el dominio y los casos de uso
  no cambian; el healthcheck puede comprobar conectividad real; el driver queda
  confinado al adaptador outbound.
- **Negativas / Trade-offs**: Dependencia `psycopg[binary]` y su huella;
  duplicación controlada de repositorios con paridad que mantener; dialectos SQL
  distintos; la modalidad PostgreSQL exige Compose y configuración de entorno.
