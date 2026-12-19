# Module egress policy (contract v1)

**Status: frozen 19 December 2026.** This is the network rule every module declares and is tested
against. It extends `docs/architecture/MODULE_SECURITY_STANDARD.md` section 5.

## 1. Default

- `allowed_hosts: []` means **no outbound network**. A module with an empty list must fail an
  outbound connection attempt and report it in its log and audit trail.
- Allowed hosts are listed one by one in the module's registry record (and its local config in
  standalone mode). Wildcards are not allowed. Each entry is a scheme and host, for example
  `https://api.example.org`.
- No proxy variables from the central environment are inherited by a module process.

## 2. Always blocked unless explicitly allow-listed as a local dependency

- Loopback (`127.0.0.0/8`, `::1`, `localhost`) other than the module's own listener.
- Private ranges (`10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`, `fc00::/7`).
- Link-local (`169.254.0.0/16`, `fe80::/10`) and cloud metadata endpoints
  (`169.254.169.254`, `metadata.google.internal`).
- Multicast, broadcast and unspecified addresses (`0.0.0.0`, `::`).
- Credentials or user data in a URL, and any redirect to a blocked host.

## 3. Limits on every outbound request

| Limit | Default | Rule |
|---|---|---|
| Connect and read timeout | 10 s each | A slow host cannot hold a request open |
| Response size | 2 MB download, 20 000 characters of text | Cut at the cap, never unbounded |
| Redirects | 5 hops | Every hop is re-checked against the allow-list |
| Retries | 2 | Only connection failure, 429 and 5xx; exponential backoff with jitter |
| Request headers | No central secrets | The user's master token and device tokens never leave zone 1 |
| Content type | Text or JSON only unless the capability declares another media type | Other types refused |

## 4. Audit and failures

- Every outbound call writes an audit event with host, capability, status, byte count and
  duration. Payload content is not logged.
- A refused host returns `403 forbidden`; an unreachable allowed host returns `503 unavailable` or
  a capability result marked `degraded`. The error message names the host rule, never a secret.
- Untrusted text fetched from a host enters a prompt or output only through the untrusted fence
  and is marked `provenance.untrusted: true`.
- A module never fetches a URL supplied by a model or a page unless the calling capability is
  itself the allow-listed fetch capability.

## 5. Test evidence required at Stage D

1. A test that an empty allow-list refuses a connection attempt before any socket is opened.
2. A test that a blocked range and a metadata address are refused.
3. A test that a redirect to a blocked host is refused.
4. A test that the response and text caps cut an oversized answer.
5. A secret-scan and log check proving no token or private payload is written.
