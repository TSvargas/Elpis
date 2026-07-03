# Departments

Use this reference when resolving ownership across Elpis.

## Department Map

| Department | Role | Current state | Runtime rule |
|---|---|---|---|
| `connections` | Meta-layer for routing and building intelligence | Active | Use for create/update/deprecate/routing and cross-cutting governance |
| `tatico` | Strategy and direction | Partially active through `tatico-estrategista` | Use for strategic analysis, prioritization, planning direction |
| `aquisicao` | Acquisition and revenue motion | Planned | Create agents/tasks/workflows through `connections` before domain execution |
| `projetos` | Delivery/projects | Planned | Create agents/tasks/workflows through `connections` before domain execution |
| `controladoria` | Finance/control/operations | Planned | Create agents/tasks/workflows through `connections` before domain execution |
| `x` | Cross-department workflows | Structural folder | Use when a workflow formally crosses department boundaries |

## Routing Rules

1. If the user asks to build or change the harness itself, route to `connections`.
2. If the user asks for strategy, route to `tatico`.
3. If the target department has no active agent/task/workflow yet, use `connections` to create the missing asset instead of pretending it exists.
4. If work crosses departments, use `workflows/x/{processo}.yaml` when it exists; otherwise route through `elpisArk`.
5. While second-layer orchestrators are planned but absent, `elpisArk` holds department-level orchestration.

## Orchestration Chain

Current active chain:

```text
elpisArk -> tatico-estrategista
```

Planned second layer:

```text
elpisZeno      -> Tatico
elpisWesker    -> Aquisicao
elpisSpencer   -> Projetos
elpisAlfred    -> Controladoria
```

Until those orchestrators exist on disk, do not invoke them as active agents. Record them as planned/hold state when relevant.
