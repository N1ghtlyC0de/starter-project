# ADR-003: Adopción de Arquitectura Hexagonal (Puertos y Adaptadores) para IncidentOps

- **Estado**: Propuesto
- **Fecha**: 2026-11-24
- **Autor(es)**: Equipo de Arquitectura & SRE — IncidentOps
- **Reemplaza a**: *(Opcional: `ADR-XXX`, parcial o totalmente)*

---

## 1. Contexto y Problema

IncidentOps (Semana 1) concentra la lógica de negocio —triaje determinista, evaluación
de SLA y repositorio SQLite— en módulos importados directamente entre sí
(`src.models`, `src.sla_calculator`, `src.triage_rules`, `src.incident_repository`),
sin una frontera explícita entre reglas de dominio, casos de uso e infraestructura. El
roadmap (`docs/ROADMAP.md`) prevé varios canales de consumo (web y terminal, con MCP
como evolución futura) y motores de base de datos relacional intercambiables. La
decisión arquitectónica estructural y difícil de revertir es **cómo separar el núcleo
de negocio de los mecanismos de entrada y salida** para que nuevas interfaces o un
cambio de motor de persistencia no obliguen a modificar las reglas de triaje y SLA.

Restricciones vigentes: Python 3.10+, solo biblioteca estándar salvo `tiktoken`,
determinismo y pureza en el cálculo de SLA, contratos públicos actuales intactos y sin
reescritura de `src/models.py` (ADR-002).

---

## 2. Opciones Consideradas

1. **Opción A — Arquitectura en capas tradicional acoplada a FastAPI/SQLite**:
   - *Ventajas*: Estructura familiar y rápida de implementar; menos archivos y menos
     código de ensamblaje; el equipo ya domina el patrón; adecuada si solo existiera
     una interfaz web y un único motor de datos.
   - *Desventajas*: Las rutas HTTP y el acceso a SQLite conocen directamente las
     entidades y las reglas de negocio; añadir CLI, MCP o cambiar de motor de BD
     obliga a tocar la lógica de triaje/SLA; el dominio no puede probarse sin
     levantar el framework web o la base de datos; acoplamiento alto y reversión
     costosa una vez proliferan las dependencias.

2. **Opción B — Arquitectura Hexagonal (Puertos y Adaptadores)**:
   - *Ventajas*: El dominio (`src/domain/`) no depende de frameworks ni de BD; los
     casos de uso se orquestan en `src/application/` mediante `IncidentService` y
     puertos tipados con `typing.Protocol`; los adaptadores de entrada
     (`src/adapters/inbound/`: REST, CLI, futuro MCP) y de salida
     (`src/adapters/outbound/`: SQLite, futuro motor relacional) se conectan mediante
     esos puertos; permite añadir interfaces y sustituir motores de persistencia sin
     modificar el núcleo; alineada con el roadmap de multi-interfaz y contenedores.
   - *Desventajas*: Más capas, más archivos y más código de mapeo/ensamblaje;
     curva de aprendizaje para `typing.Protocol` como puertos; sobre-ingeniería
     aparente mientras solo exista una interfaz y SQLite.

---

## 3. Decisión Arquitectónica

Se adopta la **Opción B (Arquitectura Hexagonal)**. La motivación dominante del
roadmap es la multiplicidad de interfaces y la portabilidad de la persistencia;
mantener esas variantes fuera del núcleo es la decisión estructural que reduce el
costo de cambio a futuro. La dependencia apunta siempre hacia adentro: los
adaptadores dependen de la aplicación y esta del dominio, nunca al revés. El dominio
conserva las reglas de triaje y SLA sin importar REST, CLI, MCP ni el motor de BD.

```mermaid
graph TD
    subgraph Adapters_Inbound ["src/adapters/inbound/ (REST, CLI, futuro MCP)"]
        A1[Controladores REST]
        A2[Comandos CLI]
        A3[Servidor MCP futuro]
    end

    subgraph Application ["src/application/ (Casos de uso + Puertos)"]
        B1[IncidentService]
        B2[Puertos: typing.Protocol]
    end

    subgraph Domain ["src/domain/ (Entidades y reglas de negocio)"]
        C1[Incident, TriageResult, SLAEvaluation]
        C2[Reglas de triaje y cálculo de SLA]
    end

    subgraph Adapters_Outbound ["src/adapters/outbound/ (SQLite, futuro motor relacional)"]
        D1[Repositorio SQLite]
        D2[Repositorio relacional futuro]
    end

    A1 --> B1
    A2 --> B1
    A3 --> B1
    B1 --> B2
    B2 -.-> C1
    D1 -.-> B2
    D2 -.-> B2

    style Domain fill:#e1f5e1,stroke:#2e7d32
    style Application fill:#e3f2fd,stroke:#1565c0
    style Adapters_Inbound fill:#fff3e0,stroke:#ef6c00
    style Adapters_Outbound fill:#f3e5f5,stroke:#7b1fa2
```

---

## 4. Consecuencias y Trade-offs

- **Positivas**: Desacoplamiento de frameworks de entrada (REST/CLI/MCP) y del motor
  de persistencia; el dominio se prueba sin infraestructura; nuevas interfaces y BDs
  se añaden sin tocar las reglas de triaje/SLA; mayor portabilidad para ejecución en
  contenedores; fronteras arquitectónicas explícitas y verificables.
- **Negativas / Trade-offs**: Mayor número de capas y archivos; código adicional de
  mapeo y ensamblaje entre adaptadores, aplicación y dominio; curva de aprendizaje
  del equipo en `typing.Protocol`; complejidad inicial no amortizada hasta que aparezca
  la segunda interfaz o el segundo motor de BD.
