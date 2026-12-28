# Telemetry-Free Update Notification

SKYLAR must not send telemetry. Update checks need the network, but the user should learn about new versions without being tracked.

## Design

- The API checks a static version file at a known URL only when `SKYLAR_NETWORK_ALLOWED=1`.
- The version file contains the latest version string and a changelog URL.
- No user data, device id, or usage data is sent.
- The check runs at most once per day and is cached locally.

## Offline mode

- When offline, the check is skipped silently.
- A local changelog file (`CHANGELOG.md`) is the fallback for offline users.
- The UI shows "update available" only after a successful check.

## Privacy rule

- No analytics, no crash reports, no usage metrics.
- The only outbound request is the version file fetch.