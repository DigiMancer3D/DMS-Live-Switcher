<div align="center">

# 🎛️ DMS Live Switcher
### Studio transitions without hunting through windows.

**Local studio control · Deck Cards · Pinboards · Pre-show timing · Paired FGF automation**

![Python](https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white) ![Release](https://img.shields.io/badge/Release-Alpha-F59E0B) ![Control](https://img.shields.io/badge/Control-Local--first-0F766E)

[Features](#features-at-a-glance) · [Quick start](#quick-start) · [Studio Cues](#field-guide-forge-studio-cues) · [Pairing](#local-integration-and-pairing) · [Privacy](#privacy-and-safe-publishing)

</div>

---

## What it does

DMS Live Switcher is the coordination layer for the DigiMancer studio ecosystem. Switch among registered Deck Card Widget cards, Streamer Board & Console pinboards and pre-show arrangements from one local desktop interface. It can also relay the information being presented in a private Field Guide Forge Show into a live Deck Card, without creating permanent new cards.

DMS does not replace the target applications: DCW owns cards and their output, and SB&C owns its pinboards and app-management workflow.

## Features at a glance

| Workflow | Capability |
| --- | --- |
| Deck Card rail | Switch registered cards and collections |
| Pinboard rail | Switch saved SBC pinboards and sticker arrangements |
| Pre-Show | Named segments, ordering, triggers, delays and rows |
| Timing | Countdowns, sticker timing and transition actions |
| Tethers | Additional configured connected actions |
| Live QR | Change Display: FULL-DATA / QR-DATA |
| Connection feedback | Read back state and report unavailable DCW |
| Manual Studio Cues | Registered card, pinboard and display actions from FGF |
| Automated Studio Cues | Validated live title, text, detail and QR payload delivery to a registered card |

### QR-data control

Use **Change Display**, positioned beside Hide Click, to request the global live QR-DATA/FULL-DATA state. DMS reads back the confirmed display state rather than treating a click as proof of a change. This does not erase individual cards' saved display preferences.

### Pre-Show and timing

Arrange repeatable segments such as partners, sponsors, catch-up, ending and credits. Configure row ordering, triggers, timing and tethers to suit your production. Manual controls remain available for unscheduled moments.

## Quick start

### Requirements

- Python 3, Tkinter and dependencies required by the included setup or launcher files.
- [Deck Card Widget](https://github.com/DigiMancer3D/Deck-Card-Widget) for deck rendering.
- [Streamer Board & Console](https://github.com/DigiMancer3D/Streamer-Board-Console) for pinboard operations.
- [Field Guide Forge](https://github.com/DigiMancer3D/Field-Guide-Forge) only for FGF cues.

```bash
git clone https://github.com/DigiMancer3D/DMS-Live-Switcher.git
cd DMS-Live-Switcher
bash ./run.sh
```

Use the installed environment and documented launcher if different. `dms_live_switcher.py` is the main controller. Avoid substituting an older standalone source for a working installation.

### First integration test

1. Start DCW and SB&C if using pinboards, then launch DMS. Configure app locations as needed.
2. Register a saved collection/card and select it. Check the actual DCW output.
3. Request QR-DATA and FULL-DATA and verify the confirmed state.
4. Verify the unavailable-state response when DCW is stopped, then restart it before further testing.

## Field Guide Forge Studio Cues

FGF private Show HTML can send a paired cue when navigating pages, highlighting sections or sources, or selecting supported viewer objects. The compatible hybrid bridge introduced with FGF alpha.49.0 supports two complementary actions:

| Action | DMS responsibility |
| --- | --- |
| Manual Cue | Resolve the registered card/collection, optional board and display action |
| Automated Cue | Validate the registered card and four-string live payload; deliver it to DCW for temporary projection |

FGF resolves automatic card choice (including Base Card (0) or appropriate special cards) and decides which action wins when events clash. DMS does not infer FGF page categories or author the overlay. DCW applies the visual design, text and QR rendering.

```mermaid
sequenceDiagram
    participant F as FGF private Show
    participant D as DMS
    participant C as Deck Card Widget
    participant S as SBC pinboard
    F->>D: Paired cue with registered card/board reference
    D->>D: Validate identity and optional automated payload
    alt Valid manual action
        D->>C: Select saved card / display
    else Valid automated action
        D->>C: Project live title, main text, details and URL
        C-->>D: Render acknowledgement
    else Invalid or unknown reference
        D-->>F: Reject invalid action
    end
    opt Valid assigned pinboard
        D->>S: Switch board
    end
    D-->>F: Delivery result where available
```

The automated payload uses the existing authenticated local `/v1/cue` bridge and the deck-side `fgf_automated` IPC command. The four fields are bounded strings: title 500, main text 4,000, detail 5,000 and URL 2,000 characters. The HTTP cue body is limited to 64 KiB. Unsupported fields, non-HTTP(S) links, literal local/private IPs, localhost and obvious credential query parameters are rejected. These checks do not detect every private URL or secret. The bridge uses exact registered collection/card identities, not guessed labels. An acknowledgement is stronger than mere request acceptance; neither substitutes for checking the actual output in OBS. The automated acknowledgement path has a four-second timeout. FGF's Cue Diagnostics distinguishes accepted, acknowledged, blocked and failed actions.

### Test automated delivery

- Install the matching DMS and DCW bridge modules before enabling the FGF feature. Restart both programs after source updates.
- Register the real Base Card (0) and other intended card/board assets. Import the corresponding saved `.buttstore` into FGF.
- Use FGF's four automation toggles or individual cue assignments, save the project and export fresh private Show HTML.
- Pair, enable Auto Cues and use Cue Diagnostics to test manual selection first, then automated current-page injection.
- Check two different source links, a linkless section, a manual override and resumption of automation. Verify that original saved card fields and artwork remain unchanged.

FGF can suspend its own automation while leaving the last output on screen. Existing manual DMS controls and pre-show actions remain available. See [FGF Studio Cues](https://github.com/DigiMancer3D/Field-Guide-Forge#studio-cues) for detailed authoring instructions.

## Local integration and pairing

DMS listens on `127.0.0.1:48373` for the local FGF bridge. Use the right-click option on **Change Display** to copy the FGF pairing code, then enter it at the private broadcaster's UNPAIRED prompt. The active pairing is session-local; do not embed it in a project, export or source repository. Unknown card/board IDs are rejected rather than silently substituted.

> [!CAUTION]
> Do not expose the loopback service to the Internet or publish private Show HTML. The bridge is designed for local paired studio operation. Link checks and payload limits are not a complete privacy or content-safety filter.

## Source map

| File | Responsibility |
| --- | --- |
| `dms_live_switcher.py` | Desktop controller and show actions |
| `dms_qr_display_switcher.py` | Live QR controls, paired cue bridge and delivery acknowledgement |
| `fgf_automated_payload.py` | Automated payload validation |
| `dms_live_deck_bridge.py` | Distributed deck-side integration |
| `fgf_live_template.py` | Deck-side temporary rendering helper distributed with the integration |
| `switch_core.py`, `tether_core.py`, `deck_order.py` (where present) | Switching, tethers and ordering |
| `run.sh`, `verify.sh`, `scripts/`, `tests/`, `assets/` | Launch, verification and supporting resources |

For the full hybrid update, ensure the active DCW installation also receives the compatible deck-side bridge, payload validator and rendering helper. Adding them to the DMS repository alone does not update a separate installed DCW process. Keep the existing main controller and user settings unless the appropriate updater explicitly changes them.

### Testing after updating source

```bash
python3 -m py_compile dms_live_switcher.py dms_qr_display_switcher.py fgf_automated_payload.py dms_live_deck_bridge.py fgf_live_template.py
```

This checks syntax only. The real running DMS/DCW connection and actual QR output require local testing. The hybrid bridge was tested using simulated responses and a headless rendering adapter; the maintainer later confirmed automated cues working in their studio. It remains an integration alpha.

## Privacy and safe publishing

Do not commit actual `.buttstore` or `.sboard` files, show layouts, pairing codes, personal paths, backup archives or local runtime data (including `~/.local/share/dms-live-switcher/`). The last automated payload can remain in the local IPC command file even though DCW does not save it as a card. Send only data suitable for live presentation. Publish source and sanitized test fixtures rather than production state.

## Troubleshooting

| Problem | Check |
| --- | --- |
| FGF is paired but nothing changes | Auto Cues, registered asset identities, live processes and diagnostics |
| Manual cues work but automated cues do not | Matching payload/bridge/renderer modules in both applications, registered eligible base card and fresh Show export |
| Accepted but not acknowledged | Inspect DCW process and IPC acknowledgement; verify actual output |
| Change Display reports OFFLINE | Start DCW, check its bridge and restart DMS |
| A QR-pinned card remains QR | Its saved preference and global override are separate |

## Related projects

[Deck Card Widget](https://github.com/DigiMancer3D/Deck-Card-Widget) · [Streamer Board & Console](https://github.com/DigiMancer3D/Streamer-Board-Console) · [Field Guide Forge](https://github.com/DigiMancer3D/Field-Guide-Forge) · [DMST](https://github.com/DigiMancer3D/DMST)

Built by **[DigiMancer3D](https://github.com/DigiMancer3D)**.
