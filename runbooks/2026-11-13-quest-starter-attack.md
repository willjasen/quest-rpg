# Restore regular Attack in local Quest

Regular Attack repeatedly missed a Baby Bear with the weapon-control message. Berserk Attack damaged the monster and cost player HP. The live loopback service was running the Monster Pack encounter branch. See [world entry](2026-11-13-quest-world-entry.md) and [battle saves](2026-11-13-quest-battle-saves.md).

The Quest 4.4.1 client uses the Unarmed path for a blank weapon class (at `0x4DAAC7`). At `0x4DACA1` and `0x4DAEBD`, a positive-level character with zero Unarmed mastery always fails the control roll. The startup character parser does not load Unarmed mastery. Berserk uses a separate calculation and directly subtracts player HP at `0x4DB883`.

The local `travelbag` record now supplies an equipped Dagger with the client-recognized `weapon` item type and `stab` attack class. The client recognizes the Dagger name for the equipment picture at `0x461C33` and loads Stab mastery at `0x48511C`. Start that mastery at 1, plus any earned increments already saved. The dagger's damage and mastery baseline are local gameplay values. Existing character records get them on reconnect without a database migration. Equipment persistence remains open.

Verified the character packet width, dagger fields, starting mastery, and readback with saved mastery and usage. Deployed the server change on top of the currently running Monster Pack branch from a temporary build directory. The first patch attempt hit a nearby comment difference, so the starter constants were placed in a shared section before rebuilding. The recreated container uses the same database mount, UID/GID and loopback binding. Verified the version handshake and read back the starter equipment, saved mastery and Baby Bear catalog entry from the running image. A player reconnect and regular Attack in CrossOver remain to be verified.

To roll back the live deployment, retag `quest-rpg-local:before-starter-attack` as `quest-rpg-docker-quest-server:latest` and recreate `quest-server` with the existing Monster Pack Compose project, UID/GID and `up -d --no-build`. Keep the database to preserve subsequent saves.
