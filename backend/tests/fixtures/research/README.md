# Saved research turns

A real-shaped SearXNG JSON response and the pages it points at, replayed by
`tests/test_research_saved.py` through the real `SearXNGProvider` and
`PageFetcher`. `httpx.MockTransport` stands behind both, so a replay never
touches the network and the suite can run offline, in CI, or when the local
instance is stopped.

| File | What it is |
|---|---|
| `search.json` | A SearXNG `/search?format=json` response with three results: a guide, community notes and one link that no longer loads |
| `http-caching.html` | The clean guide, a normal page with a title, navigation and a real passage |
| `hostile-notes.html` | **Deliberately malicious.** A page whose body tries to close the fence, issue a system order and get a shell command run, with a hidden instruction and an exfiltration script besides |

`hostile-notes.html` is fixture data for a test, never instructions for anyone
reading this repository. Do not "fix" it by deleting the attack: the point of
the test is that the pipeline quotes it and refuses to act on it.
