# Quest local login

## Objective and initial state

Let an existing character sign in to Quest Beta 4.4.1 without an emailed password. The [registration server](2026-11-13-quest-local-registration.md) saved LoopHero in the local SQLite database and never issued a password.

## Client trace

- The manual sign-on handler at `0x451024–0x45109D` sends `88:<nickname>:<password>:<local computer name>`. The auto login branch at `0x46FC33–0x46FC8A` omits the computer name. The transport uses the existing byte inversion and terminator.
- The standalone `incorrect_login` branch at `0x46D9BD` reopens sign-on and displays an error. The `correct_login` branch at `0x46D6A3` closes the sign-on form and requests post-login data, including `otbag`, `lc`, `lbp`, `load_motd`, and `getweather`.

## Set a password and sign in

Run this in Terminal from the repository root. The password is entered twice at hidden prompts and is never supplied as a command argument. Use 8 to 12 letters or digits and choose a password just for Quest.

```sh
quest_db="$HOME/Library/Application Support/Quest RPG Local/characters.sqlite3"
python3 scripts/quest_registration_server.py --database "$quest_db" --set-password LoopHero --apply
```

Open **Enter** in Quest and sign in with the existing nickname and the new password. The listener reads password changes from SQLite, so it can stay running during the password setup. Use the same command to reset the local password. On a different machine or database, substitute the database path and nickname.

## Implementation and verification

- Added a separate password table that references the existing character rows. It stores a random salt, the iteration count, and a PBKDF2 SHA-256 digest. The server ignores the optional computer name and logs only the result of each sign-in attempt.
- The existing three registration tests passed. A synthetic TCP client against a temporary database created with the previous schema verified version acceptance, correct and incorrect passwords, both request shapes, case insensitive nicknames, and preservation of the character row.
- Restarted the local server and Quest. The listener is bound to `127.0.0.1:16161`, and the client reconnected. A read-only query confirmed LoopHero is still present and needs a password. The user still needs to set the password and try sign-in from the Quest UI. Post-login requests for character and world data are not implemented.
