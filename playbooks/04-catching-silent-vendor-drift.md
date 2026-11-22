# Catching silent vendor drift

`watch --init` records a baseline, and later runs compare the service with that
reviewed snapshot. A change is a signal to investigate, not proof of an attack:
planned releases, certificate renewal, and normal content changes can all
produce a new hash.

## Set up a useful baseline

1. Ask the service or vendor owner to confirm the target URL and the expected
   maintenance window.
2. Run `audit-commons watch --target https://service.example --baseline
   service-baseline.json --init` after a known-good release.
3. Review the JSON snapshot. It contains selected headers and hashes, not the
   response body.
4. Store the reviewed file in a private, access-controlled repository or
   monitoring workspace. Do not commit credentials or personal data.
5. Schedule the comparison, and name a person who receives and investigates
   an alert.

The watcher checks the target's TLS certificate fingerprint, selected HTTP
headers, and a hash of at most the first 64 KiB of the response. When the target
is a loopback URL ending in `/agent`, it also hashes responses to the two
fictional safety prompts. It checks a short list of ports only for an
unambiguous loopback host; it never probes ports on a remote target.

## When it alerts

Compare the change with the vendor's release notes and your own deployment
records. Confirm the result with a second safe observation and contact the
vendor using a known support channel. Do not automatically block or modify a
vendor based on a hash change alone. Update the baseline only after an owner
reviews and accepts the new state.
