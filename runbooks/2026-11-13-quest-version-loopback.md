# Quest version check on loopback

## Objective and initial state

Verify that the installed Quest Beta 4.4.1 client accepts the response predicted in the [version handshake analysis](2026-11-13-quest-version-handshake.md). Its existing configuration points to `127.0.0.1:16161`, with no login credentials configured for the probe. One Quest process was open from earlier research, and no listener was bound to that port.

## Procedure

1. Start the existing loopback probe with `python3 scripts/quest_local_server_probe.py --listen --reply-hex 'c6 ce c5 ce 56' --timeout 120`.
2. Restart only Quest in the existing CrossOver bottle. Confirm the client sends the captured version request and the probe returns the five bytes for `91:1©`.
3. Check the client window title for the version acceptance branch. Observe any automatic follow-up without entering credentials.

## Results

- Restarted the prior Quest process and launched a single instance in the existing bottle with CrossOver's `wine --bottle ABSOLUTE_BOTTLE_PATH --workdir 'C:\Program Files (x86)\Quest' --no-wait 'C:\Program Files (x86)\Quest\client.exe'`.
- At 6:46:08 a.m. EST, the probe captured `c6 cf c5 bf da cb cb ce c2 de d5 56` (decoded `90:@%441=!*©`) over TCP and returned `c6 ce c5 ce 56` (decoded `91:1©`). The user's 6:46:38 a.m. screenshot showed “quest master server is allowing your version...”, confirming the acceptance branch in the running client.
- Both ends of the TCP socket remained established during observation. The probe reported one captured payload at shutdown, so there was no automatic follow-up during this run. The user confirmed that both Create and Enter were clickable after acceptance. The test did not verify account registration or login.
- Stopped the probe after collecting the evidence and left the restarted Quest client open. The existing loopback configuration needed no edits. This verifies the 4.4.1 version acceptance exchange. Other reply values and the login/registration paths remain untested.
