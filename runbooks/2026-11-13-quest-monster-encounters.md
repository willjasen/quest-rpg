# Use the Monster Pack in local battles

The CrossOver client had all 144 JPEGs installed, but every accepted encounter received a hard-coded Slime reply. The [world entry trace](2026-11-13-quest-world-entry.md) shows that the client uses the encounter name and its character level to load the local JPEG. The [battle saves runbook](2026-11-13-quest-battle-saves.md) documents the server's saved-level check and persistence.

The installer preview matched all 144 installed portraits against the checksum-verified ZIP. This task uses the archived filenames as encounter names; the graphics stay in CrossOver and outside Git.

The Beta 4.4.1 executable sends `95:<level>:<distance>` at `0x4D59DA–0x4D5A54`. The incoming `23` dispatch at `0x46F9A2` calls the encounter parser. At `0x4D6B59–0x4D6B7A` it stores the first payload field as the name. At `0x4D7176–0x4D71BA` it builds the JPEG path using that name and the same level value used by the request. This confirms who supplies the name and where the client looks for the portrait; it does not reveal the original server's spawn tables.

## Local behavior

- The server chooses among the archived JPEG basenames for the saved character level. Level 1 has 18 possibilities. The previous name is excluded until the next encounter so two consecutive battles in a sign-in session look different.
- Requests must still have a matching saved level and a valid distance. Distance does not change the local pool. Levels outside 1–8 receive no encounter reply because the pack has no matching folder.
- All monsters keep the existing placeholder of 5 HP and no optional item records. The pack contains portraits, so original stats, loot, and encounter odds are still unknown.

Install the pack using the [world entry instructions](2026-11-13-quest-world-entry.md), then run the updated server using the [Compose setup](2026-11-13-docker-compose-server.md). Sign in and trigger successive battles in the grass. The server log names the chosen portrait; the client should display it. If the name appears without a portrait, compare the selected name and character level with the files in the client directory.

## Verification and deployment

- Compared the catalog against the ZIP: all 144 portrait paths match exactly. The installer preview confirmed the same portraits are installed in CrossOver.
- Git whitespace and Compose configuration checks passed, and the Docker image built with the new catalog module.
- Recreated the existing `quest-server` under the same Compose project using `docker compose -p quest-rpg-docker up -d --no-build quest-server` after building the image. Confirmed startup and the existing database bind mount, user, and host loopback port `16161`. No second Quest client was launched. Rendering a non-Slime encounter in CrossOver still needs confirmation.
- To roll back, rebuild and recreate the service from the previous source revision with the same Compose project and data directory. The encounter change requires no database migration.
