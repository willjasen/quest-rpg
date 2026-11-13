# Quest world entry and first encounter

## Objective and initial state

Open the world after local sign-in and restore the missing player sprite and monster portrait in Quest Beta 4.4.1. The client could sign in, then stalled on unsupported requests. After adding initial replies, it showed Llirrem but rendered the player as a black tile and opened a blank battle screen when entering the grass. The installed client already had map files but lacked the separate Monster Pack. See the [local login runbook](2026-11-13-quest-local-login.md).

## Client trace

- After `correct_login`, the client requests `otbag`, `lc`, `lbp`, `load_motd`, and `getweather` (send sequence near `0x46D908`). `travelbag:<fields>` reaches the full character parser at `0x483BB0` via `0x472D29`. The first `load_motd:<message>` reply opens the main form via `0x471E46`; the client loads Llirrem from its local files.
- The sprite index starts at zero. The map requests `spritenum` at `0x4B36A3` if it is unset. The reply handler at `0x470111` stores the index without redrawing. The world renderer at `0x4B6710` indexes the sheet in PE bitmap resource 264; its first frame for index zero would use a negative horizontal offset. The server now sends sprite index 1 with the initial character record, before the MOTD opens the map. It is a generic sprite.
- The forest encounter path sends `95:<level>:<distance>` at `0x4D59DA`–`0x4D5A54`. Incoming command `23` calls `0x4D6A10` via `0x46F9A2`. It reads the name, loads the matching local portrait under `graphics/monsters/level<level>/<name>.jpg`, reads HP and the optional item variant, and calls the player battle renderer at `0x4D7EF0`. Variant 0 omits the item records.

## Run locally

Use the existing loopback configuration and SQLite database. From the repository root:

```sh
quest_db="$HOME/Library/Application Support/Quest RPG Local/characters.sqlite3"
python3 scripts/quest_registration_server.py --database "$quest_db" --apply
```

Download the [Monster Pack ZIP](https://web.archive.org/web/20070315194034id_/http://questrpg.org:80/download/monsterpack.zip) linked by the [archived download page](https://web.archive.org/web/20070315194123/http://questrpg.org/index.php?quest=download). Save it outside the checkout. With the ZIP and installed Quest directory paths:

```sh
python3 scripts/install_monster_pack.py /path/to/monsterpack.zip /path/to/Quest
python3 scripts/install_monster_pack.py /path/to/monsterpack.zip /path/to/Quest --apply
```

The installer verifies the archived ZIP checksum, accepts only portrait JPEGs, and leaves any existing monster folder untouched. To roll back a fresh installation, move the newly added `graphics/monsters` directory out of the game folder. No game executable or account data changes.

Sign in, dismiss the blue welcome panel, and walk into grass near town. The server supplies one fixed level 1 Slime with 5 HP for a level 1 encounter request; farther encounters are unsupported.

## Verification and remaining work

- Installed 144 JPEGs across levels 1–8 in the CrossOver bottle. The installer verified every installed file against the archive.
- Verified the installer preview made no writes, then installed and verified the pack in a disposable Quest folder. Python syntax and Git whitespace checks passed.
- Restarted the loopback listener using the existing database and reopened Quest. The server logged version acceptance, successful sign-in, and the level 1 encounter reply. The user's screenshots showed the player on the Llirrem map, then both the player and Slime in battle with the action controls enabled.
- The town screen still showed loading and repair labels. Starter stats, skills, and equipment are placeholders. Chest and corpse replies, higher-level encounters, battle completion, and persistent progression remain unimplemented or unverified.
