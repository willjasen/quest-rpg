# F16 explicit solo save controls

## Objective

Complete the remaining explicit save/load/reset interaction for issue #32 while preserving the existing version 1 browser-local autosave and corruption safeguards.

## Initial state

Supported solo progress saved automatically and resumed on reload, but the world offered no explicit save, load or reset action. Corrupt and incompatible saves were preserved and blocked new-game startup.

## Actions

- Added Save now, Load saved game and Reset saved game controls to the solo world.
- Added a reset confirmation dialog and a reset action on the landing view for corrupt saves.
- Reset removes only the `quest-solo-save-v1` browser-local record after successful storage access, then reloads the landing view.
- Explicit load validates the existing version 1 record before reloading the browser snapshot.
- Preserved existing autosave, competing-tab detection and storage-denial behavior.

## Verification

- Restored the private Playwright environment with `.venv` and Chromium.
- Added focused Playwright coverage for explicit save/load restoration and confirmed reset.
- Ran the two focused save-control tests successfully.
- Ran the full 32-test solo movement suite successfully.

## Final state

The browser has one explicit local save slot backed by the existing version 1 record. Save/load/reset failures remain visible, and corrupt or incompatible records are not replaced implicitly.

## Remaining work

- Multiple named save slots remain future work.
- Schema migrations for incompatible future or older records remain future work.
- Cross-device backup and synchronization are outside the browser-local design.
