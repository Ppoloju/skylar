# First production slice and day-one plan

**Status:** Assessment only. The recommended slice is not approved and not authorised.

## 1. Proposed slice

E03 fake-provider extraction and central adapter behind a default-off feature flag.

## 2. Assessment

E03 has no required upstream module, is light on hardware and has a clear fake mode. It can prove the contract, authentication, adapter, error handling, timeout, cancellation, feature flag and rollback path.

However, the slice is not implementation-ready because:

- Contract v1 is still draft.
- Wave 0 does not exist.
- A5 is absent.
- A1 and A9 are not complete.
- D5, D6, D7, D8 and D10 are pending.
- No repository, template or scoped token exists.

## 3. Day-one plan after explicit authorisation

1. Record D/Q decisions and ADR alignment.
2. Complete A1 and A9.
3. Complete Wave 0.
4. Assign E03 owner and E09 policy/audit interface owner.
5. Create only the approved E03 repository.
6. Implement E03 standalone with fake provider and optional Ollama CPU mode.
7. Run Stage C clean-clone verification.
8. Run Stage D security and licence evidence.
9. Integrate E03 through registry, ModuleClient, scoped token and feature flag.
10. Run central regression with flag ON and OFF.

## 4. Day-one controls

- Single implementation owner.
- Explicit file scope.
- No autonomous multi-agent commits until A5 is verified.
- Manual commit verification.
- Rollback to baseline if integration fails.
- Evidence and handoff after each task.

## 5. Conclusion

The slice is the safest candidate, but it is not ready until the preconditions are met and the user explicitly authorises it.
