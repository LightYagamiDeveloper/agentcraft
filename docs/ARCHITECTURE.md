# Architettura

Fonti: [SPEC.md](SPEC.md), [protocol.md](protocol.md), [README](../README.md) e codice in
`foreman/src` e `mod/src`. Questo documento riassume; le specifiche restano in SPEC.md.

## Due processi

```text
Minecraft 26.3 + mod Fabric "agentcraft" (Java 25)
   ├─ lato integrated server: entità, blocchi, costruttore dell'HQ
   ├─ lato client: schermate, renderer, HUD, keybind
   └─ DevBridge: controllo camera / screenshot / scena
            │
            │ WebSocket locale, JSON, protocollo v1
            ▼
Foreman (Node.js >= 22 + TypeScript)
   ├─ AgentManager   sessioni Claude Agent SDK ("claude" reale | "sim" scriptato)
   ├─ TaskGraph      grafo dei task con dipendenze, persistito su disco
   ├─ MessageBus     messaggi agente↔agente e agente↔utente
   ├─ Memory         file Markdown condivisi e per agente
   ├─ DecisionQueue  domande, richieste di permesso, merge
   ├─ RepoManager    worktree git, diff, merge approvati
   └─ Notifier       notifica desktop quando serve l'utente
```

- Il **Foreman è la fonte di verità**: gira come processo separato, quindi gli agenti
  continuano mentre Minecraft è chiuso. Lo stato persiste in `~/.agentcraft/` (o
  `AGENTCRAFT_HOME`) e sopravvive ai riavvii.
- La **mod è vista + input**: disegna lo stato ricevuto e invia gli intenti dell'utente,
  senza logica di business. Alla riconnessione riceve uno `snapshot` completo e ricostruisce
  la scena.

## Comunicazione

- Trasporto: WebSocket; il Foreman ascolta su `ws://127.0.0.1:${AGENTCRAFT_PORT:-7878}`,
  la mod si connette come client con riconnessione e backoff.
- Messaggi JSON, uno per frame, forma `{ "v": 1, "type": string, "id"?: string, ...payload }`.
- La fonte di verità dello schema è `foreman/src/protocol.ts` (zod), replicata in
  `mod/.../protocol/`. `docs/protocol.md` è generato e `npm run check:protocol-doc` in
  `foreman/` fallisce se è disallineato.

## Moduli del Foreman (`foreman/src`)

| File | Ruolo |
| --- | --- |
| `main.ts`, `config.ts`, `context.ts`, `runfile.ts` | avvio, configurazione, contesto, file di esecuzione |
| `server.ts`, `protocol.ts`, `protocol-examples.ts` | server WebSocket e protocollo |
| `foreman.ts`, `cast.ts`, `bus.ts` | orchestrazione, agenti, messaggistica |
| `taskgraph.ts`, `decisions.ts`, `memory.ts` | task, decisioni, memoria condivisa |
| `repos.ts`, `gitsafety.ts`, `policy.ts`, `diff.ts`, `pulls.ts` | git (worktree, diff, merge), sicurezza e policy dei comandi |
| `store.ts`, `notifier.ts`, `user.ts` | persistenza, notifiche, identità utente |

Test in `foreman/test` (Vitest, `npm test`); il typecheck è `npm run typecheck` e
`npm run check` esegue typecheck + test + controllo del protocollo.

## Moduli della mod (`mod/src/main/java/dev/agentcraft` e `client/...`)

Il client è diviso in pacchetti: `agents`, `console`, `decisions`, `dev` (DevBridge),
`diff`, `foreman` (connessione), `hq`, `hud`, `library`, `mixin`, `monitor`,
`permissions`, `taskwall`, `ui`, `world`. Documentazione della mod: [DEV.md](../mod/DEV.md)
e [FEATURES.md](../mod/FEATURES.md).

## Sicurezza del modello operativo

- Ogni task gira in un **worktree git separato** (`agentcraft/<agent>/<task>`): il checkout
  dell'utente non viene toccato dagli agenti.
- Il **merge** avviene solo quando l'utente lo approva ed è rifiutato se il checkout ha
  modifiche non committate; i conflitti tornano al worker che li risolve.
- **Nessun push**: gli agenti non hanno accesso di rete git, imposto dentro git stesso.
- Comandi rischiosi (scrittura fuori dal worktree, rete, operazioni distruttive) passano
  da un prompt di permesso in gioco; la policy è in `policy.ts` e `gitsafety.ts`.
- Gli agenti committano come `AgentCraft <Nome>`; solo il merge approvato usa l'identità
  dell'utente.

## Sviluppo e verifica

- Launcher: `tools/launch.ps1` (Windows) e `tools/unix.mjs` (macOS/Linux); stop con
  `tools/stop.ps1` / `node tools/unix.mjs stop`.
- Backend `sim`: squadra simulata che esercita le funzioni con modifiche git reali, senza
  consumo API.
- Test Foreman: `cd foreman; npm test` (Vitest). Build mod: `cd mod; gradlew build`.
- Galleria QA: `node tools/qa.mjs --home .agentcraft-home` (vedi [QA.md](QA.md)).
