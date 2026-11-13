# Quest Beta 4.4.1 controls and outbound protocol

These mappings come from static disassembly of the recovered x86 VB6 client. Addresses are preferred-image virtual addresses (image base `0x400000`). Payloads below are shown decoded, before the normal frame terminator and byte inversion. The paths establish what the client constructs, not what the historical server accepts or returns.

## Forest battle controls

The `[HotKeys]` loader reads these defaults from the client configuration path at `0x4571E7–0x4579F6`. The key dispatcher at `0x4B27B0` compares against the loaded settings; the selected-action dispatcher at `0x4CD180` reaches the same core routines for the named actions.

| Default key | Action | Native path and protocol effect |
| --- | --- | --- |
| A | Attack | `0x4DAA40` calculates damage locally and passes the result to `0x4DC6B0`. |
| R | Ranged Attack | `0x4DB100` calculates ranged damage locally and passes the result to the same routine. The selected-action path checks for a bow or thrown weapon. |
| B | Berserk Attack | `0x4DB690` calculates the result locally, including a too-weak branch, then calls the same routine. |
| F | Flee | `0x4DC0F0` branches locally on success. Success sends `set_stats_run_battle:<hp>:<flask-string>:<flask-value>` at `0x4DC294`; failure prints an escape-failure message and takes the enemy-turn path without that send. |
| H | HP Heal | `0x4DB9C0` changes HP and flask state locally, then can advance the enemy turn. No dedicated heal command appears in the action body. |
| M | MP Heal | `0x4DBDA0` changes MP and flask state locally, then can advance the enemy turn. No dedicated heal command appears in the action body. |
| L | Leave Area | The key branch at `0x4B2E24` invokes a form method behind an enabled-state check. The named Leave Area action calls the return helper at `0x4CD959` and has a gated send of `118:1:0:<value>` at `0x4CD9E9`. The last field is a local value plus one; its meaning and the server reply are unknown. |

The loader also assigns **Y** to `Spell_1_key`; the key branch at `0x4B2C8B` checks candidate spells with `0x489C10` and can invoke `0x48A100`. Spell payloads and the Perform Action binding were not traced in this pass.

The attacks above do not each have a distinct opcode. Their shared result routine sends `126:hand` at `0x4DC787`. The enemy-turn routine can send `126:armor` at `0x4D8C21`. The exact packets are established; equipment wear is a plausible purpose, but the send sites alone do not establish the server's handling.

Two other battle log tokens are skill progress updates. The common updater at `0x487080` adds its numeric argument to the matched skill accumulator and sends the **argument** at `0x487B43`. Thus `79:<delta>` is parry progress (branch `0x48754B`, accumulator `0x4EF654`), and `56:<delta>` is dodge progress (branch `0x4875EE`, accumulator `0x4EF664`). The skill increase routine associates the same skill records with parry and dodge messages and uses separate update commands `54` and `55`.

The flee fields come from `0x4EF31C` (current HP), `0x4EF460` (string), and `0x4EF464` (16-bit value). Both heal routines manipulate the latter pair and reset them when the flask runs out. Their exact item encoding remains unknown. The win and loss paths also construct `battle_won:` and `battle_lost:` reports (sends at `0x4DD1A7` and `0x4D93DC`); their full schemas remain open.

## World and chat

| Action | Decoded send | Evidence |
| --- | --- | --- |
| Move or remain in the world | `39:<x>:<y>:<activity-state>:<map-id>` | Builder `0x48EFC0`, send `0x48F0E4`. X and Y are serialized VB Singles. State comes from `0x4EF0FC`; map ID comes from `0x4EF6FA`. |
| Send public chat | `1:<message>` | Chat submit routine `0x49D710`, send `0x49E1F8`; previously observed on loopback. |
| Send private chat with `/msg <recipient> <message>` | `2:<recipient>:<message>` | Command branch at `0x49F0AB`, send `0x49F510`; the same values form the local outgoing message label. Incoming private chat was not traced. |
| Toggle Decline PvP/PK | `32:0` or `32:1` | Toggle routine `0x4B15C0`; `32:1` accompanies enabling decline and `32:0` clearing it. Clan tags and map transitions can restrict or reset the setting. |
| Confirm quit | `quit` | Confirmation and send at `0x4E180F–0x4E1870`. This path passes the bare token to the sender. |

The map loader associates IDs **1** with Llirrem, **3** with Rothar, **4** with Dungeon, **5** with Velgrad and **6** with Noslin (`0x4B4499–0x4B4F4F`). The earlier loopback trace's final `1` is consistent with Llirrem. The preceding `0` is a separate client activity state: the return-to-map path writes 0, and entrances such as Mining, Witch and Barracks write 2. The full state enumeration and coordinate units remain unresolved.
