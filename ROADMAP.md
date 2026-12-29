---
repo: LightYagamiDeveloper/agentcraft
tags: [roadmap]
---
# Roadmap

## Obiettivo

Studio multi-agente dentro Minecraft: agenti Claude che pianificano e scrivono codice in worktree separati, con
revisione umana del diff prima del merge.

## Fatto recente

- Fork standalone documentato: CHANGELOG basato sulla storia git verificabile, README con indice e sezioni Contributing
  e Credits, template issue e pull request.
- 2026-11-21: pipeline GitLab reale al posto dello stub.
- Ultimo commit upstream registrato prima della storia del fork: 2026-10-07 (badge dei modelli sulle targhette e
  visualizzazione dei comandi Codex).

## In corso

- Nessuna PR aperta.
- Il lancio dell'applicazione non � stato ritestato dopo le modifiche.

## Prossimi passi

1. Ritestare il lancio (build Fabric e avvio del gioco) e annotare l'esito.
2. Configurare `ANTHROPIC_API_KEY` per provare gli agenti veri.
3. Controllare gli aggiornamenti di Minecraft, Fabric e Claude Agent SDK: da definire con un controllo aggiornato.
4. Riportare nel fork le modifiche dell'upstream.

## Problemi noti

- Lancio non ritestato.
- Senza chiave API gli agenti veri non possono girare.

## Blocchi

- `ANTHROPIC_API_KEY` (di Light) per provare gli agenti.
- Ambiente Minecraft/Fabric per il collaudo in gioco.
