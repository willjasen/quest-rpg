# Quest local character registration

## Objective and initial state

Create a character through the Beta 4.4.1 registration form using the existing loopback configuration. The [version test](2026-11-13-quest-version-loopback.md) enabled Create and Enter. Its probe has stopped, and the registration form is open on the disconnected client.

## Client trace

- The form populates the race list locally at `0x44ADD2–0x44B1BB`. Selecting a race sends `125:<race>` at `0x449CB6`. The command 125 receive branch begins at `0x47319A` and consumes three groups containing a skipped field and two stats, followed by name/value pairs for starting skills.
- Clicking OK sends `29:<nickname>:<email>:<gender>:<race>` at `0x44BFB1–0x44C044`. The client accepts a standalone `newuser_success` message at `0x46CFEB`, shows the success dialog with the nickname, and opens the plot history. Command `93:0` displays the duplicate nickname error.

## Implementation and verification

- Added `scripts/quest_registration_server.py`. It binds only to IPv4 loopback and requires `--apply` before it opens a listener or writes a database. It accepts the verified 4.4.1 version token, handles race previews, and commits nickname, gender, and race in SQLite before sending success. It rejects duplicate nicknames without overwriting the saved character.
- The first client attempt confirmed the list was available after reconnecting and that selecting Elf produced command 125. The screenshot showed skill names in stat slots. The corrected frame includes a skipped field before each of the three stat pairs. The numeric values are local placeholders, and the preview skill names come from the client.
- The prototype initially rejected an email field and sent `93:2`, which the original client displays as an undeliverable password email. Removed the domain check. The client still requires an email-shaped entry, so use `a@b.invalid`. The server discards that field and sends no email.
- Restarted the listener and one Quest client. The new connection passed the version check and requested a race preview. After submission, the server logged a successful insert and sent `newuser_success`. A separate read-only SQLite query confirmed the test character's nickname, gender, and race. The user confirmed submitting the form. The success dialog was not independently observed.
- Three automated tests passed, covering version negotiation, frames split across reads, the corrected preview format, persistence, and duplicate handling.

## Reproduce and stop

Start the server before launching Quest. Use a database path in an existing directory outside Git.

```sh
quest_data="$HOME/Library/Application Support/Quest RPG Local"
mkdir -p -m 700 "$quest_data"
python3 scripts/quest_registration_server.py --apply --database "$quest_data/characters.sqlite3"
```

Configure the client for `127.0.0.1:16161`, open Create, enter a nickname and placeholder email, choose a gender and race, and click OK. The current listener and Quest were left open for local use. Stop the listener with Ctrl+C when running it in a terminal. The character database is reusable after a restart. Login, password issuance, and gameplay need separate protocol implementation.
