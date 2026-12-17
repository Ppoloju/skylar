# Scope reconciliation matrix

Legend for coverage: `Present`, `Partial`, `Missing`.
Legend for classification: `Existing`, `Approved`, `Planned`, `Proposed`, `Deferred`, `Unresolved`, `Historical`.

| Capability or requirement | Source document | Existing idea coverage | Classification | Relevant component | Required update | Notes |
|---|---|---|---|---|---|---|
| Central platform as integration and orchestration authority | `docs/SKYLAR_MASTER_BLUEPRINT.md` §6-7 | Partial | Approved | Central platform | Clarify | Part 1 and master blueprint define central authority; idea parts describe product behaviour |
| Central user-facing application | `docs/SKYLAR_MASTER_BLUEPRINT.md` §7 | Present | Existing | Central platform | No change | FastAPI + React prototype exists |
| Policy gateway and default-deny egress | `docs/SKYLAR_MASTER_BLUEPRINT.md` §14 | Partial | Approved | Central platform | Clarify | Security rules exist in idea Part 4 and architecture docs |
| Authentication and authorisation authority | `docs/architecture/MODULE_SECURITY_STANDARD.md` | Partial | Approved | Central platform | Clarify | Scoped tokens proposed; D6 pending |
| Module registry owner | `docs/architecture/MODULE_REGISTRY_ARCHITECTURE.md` | Missing | Proposed | Central platform | Add | Registry is proposed, not implemented |
| Scheduling and coordination authority | `docs/SKYLAR_MASTER_BLUEPRINT.md` §7 | Partial | Proposed | Central platform | Add | Task board exists; module scheduling proposed |
| Central audit owner | `docs/SKYLAR_MASTER_BLUEPRINT.md` §14 | Partial | Approved | Central platform | Clarify | Audit logging documented |
| Existing functionality E01-E11 boundaries | `docs/architecture/EXISTING_MODULE_CATALOG.md` | Partial | Existing | E01-E11 | Clarify | Idea parts describe features; architecture catalog defines boundaries |
| Proposed modules M01-M17 boundaries | `docs/architecture/SPECIALISED_MODULE_CATALOG.md` | Missing | Proposed | M01-M17 | Add | Proposed only; no implementation |
| Module ownership and overlap rules | `docs/SKYLAR_MASTER_BLUEPRINT.md` §10 | Partial | Approved | Cross-cutting | Clarify | E08/M02/M11/E04/M03/E03/M01/E05/M04/E09/M14/M15 boundaries |
| Independent module repositories | `docs/architecture/MODULE_REPOSITORY_PLAN.md` | Missing | Proposed | Cross-cutting | Add | Incremental, approval-gated |
| Same-named central submodule folders | `docs/architecture/REPOSITORY_AND_MODULE_STRUCTURE_STANDARD.md` | Missing | Proposed | Cross-cutting | Add | `skylar/modules/skylar-module-<name>/` |
| Git submodule integration preference | `docs/roadmap/part-09/GIT_SUBMODULE_AND_MODULE_REPOSITORY_VALIDATION.md` | Missing | Proposed | Cross-cutting | Add | Recommended, unverified live auth/CI |
| Versioned HTTP API contracts | `docs/architecture/MODULE_API_STANDARD.md` | Partial | Proposed | Central platform | Clarify | Draft until frozen and approved |
| Health, capabilities, execute, status, cancel endpoints | `docs/architecture/MODULE_API_STANDARD.md` | Partial | Proposed | Central platform | Clarify | Draft contract |
| Asynchronous long-running tasks | `docs/architecture/MODULE_API_STANDARD.md` | Partial | Proposed | Central platform | Clarify | Draft contract |
| Scoped per-module authentication | `docs/architecture/MODULE_SECURITY_STANDARD.md` | Partial | Proposed | Central platform | Clarify | D6 pending |
| Default-deny egress | `docs/architecture/MODULE_SECURITY_STANDARD.md` | Present | Approved | Central platform | No change | Security rules documented |
| Module data isolation | `docs/architecture/MODULE_DATA_OWNERSHIP.md` | Partial | Approved | Cross-cutting | Clarify | No direct cross-module database access |
| Observability and audit trails | `docs/SKYLAR_MASTER_BLUEPRINT.md` §14 | Partial | Approved | Cross-cutting | Clarify | Audit logging documented |
| Testable error handling | `docs/architecture/API_AND_CONTRACT_ENGINEERING_STANDARD.md` | Partial | Proposed | Central platform | Clarify | Standards proposed |
| Compatibility and versioning rules | `docs/architecture/MODULE_VERSIONING_AND_RELEASE_POLICY.md` | Missing | Proposed | Cross-cutting | Add | Proposed standard |
| Rollback and migration procedures | `docs/architecture/INTEGRATION_AND_RELEASE_STANDARD.md` | Partial | Proposed | Cross-cutting | Clarify | Proposed standard |
| Python 3.12 / FastAPI / Pydantic / uv stack | `docs/architecture/ENGINEERING_STANDARDS.md` | Present | Approved | Central platform | No change | D7 pending |
| Java only for SentinelMind | `idea/part-09-appendices-a-f.md` | Present | Approved | M14 | No change | SentinelMind platform architecture |
| Local and cloud model support | `idea/part-03-voice-models-brain-tutor.md` | Present | Existing | E03 | No change | Ollama default; cloud mode optional |
| Model routing and selection | `docs/SKYLAR_MASTER_BLUEPRINT.md` §8 | Present | Existing | E03 | No change | Runtime model routing owned by E03 |
| AI agents and multi-agent workflows | `idea/part-04-apps-agents-security-avatar.md` | Present | Existing | E02 | No change | Five agents and task board |
| Memory and knowledge management | `idea/part-07-costs-data-tooling-risks.md` | Present | Existing | E04 | No change | Memory scopes and proposals |
| Retrieval-augmented generation | `idea/part-07-costs-data-tooling-risks.md` | Present | Existing | E05 | No change | Document Q&A |
| Research and information retrieval | `idea/part-08-time-and-profile.md` | Present | Existing | E11 | No change | Research module proposed as existing functionality subject to D1 |
| Context management and token economy | `idea/part-02-machine-and-tokens.md` | Present | Existing | E03 | No change | Graph-first design |
| Evaluation and quality measurement | `idea/part-03-voice-models-brain-tutor.md` | Present | Existing | E08 | No change | Quality measurement documented |
| Explainability and traceability | `docs/SKYLAR_MASTER_BLUEPRINT.md` §14 | Partial | Approved | Cross-cutting | Clarify | Audit and trace requirements |
| Multimodal capabilities | `docs/architecture/SPECIALISED_MODULE_CATALOG.md` | Partial | Proposed | M04 | Add | Proposed module |
| Chat and conversational interfaces | `idea/part-01-vision.md` | Present | Existing | Central platform | No change | Core product behaviour |
| Voice input and output | `idea/part-03-voice-models-brain-tutor.md` | Present | Existing | E06 | No change | STT, VAD, TTS |
| Desktop and other interfaces | `idea/part-04-apps-agents-security-avatar.md` | Partial | Planned | E06 | Clarify | Desktop presence optional |
| Document upload and cited Q&A | `idea/part-07-costs-data-tooling-risks.md` | Present | Existing | E05 | No change | PDF/DOCX |
| User preferences and personalisation | `idea/part-01-vision.md` | Present | Existing | Central platform | No change | Personality and preferences |
| Task and workflow visibility | `idea/part-04-apps-agents-security-avatar.md` | Present | Existing | E02 | No change | Task board |
| Notifications and approvals | `idea/part-04-apps-agents-security-avatar.md` | Present | Existing | E02 | No change | Approval workflows |
| Workflow automation | `idea/part-04-apps-agents-security-avatar.md` | Present | Existing | E07 | No change | App linking and automations |
| Tool integrations | `idea/part-04-apps-agents-security-avatar.md` | Present | Existing | E07 | No change | Google and app linking |
| Software engineering assistance | `docs/research/devpilot/DEVPILOT_REQUIREMENTS.md` | Partial | Proposed | M12 | Add | DevPilot read-only by default |
| Repository understanding | `docs/research/devpilot/DEVPILOT_ARCHITECTURE.md` | Partial | Proposed | M12 | Add | Read-only analysis |
| Code analysis and review | `docs/architecture/MODULE_SECURITY_STANDARD.md` | Partial | Proposed | M12/M14 | Add | DevPilot + security tools |
| Development-agent coordination | `docs/roadmap/part-08/ORCHESTRATION_ARCHITECTURE.md` | Missing | Proposed | Cross-cutting | Add | Six-tool governance |
| Controlled execution and approval boundaries | `docs/roadmap/part-08/FAILURE_ESCALATION_AND_ROLLBACK_GOVERNANCE.md` | Partial | Proposed | Cross-cutting | Add | Approval-gated |
| GitHub and development environment integration | `idea/part-05-repository-and-setup.md` | Present | Existing | E07 | No change | Git and GitHub |
| Authentication and access control | `idea/part-04-apps-agents-security-avatar.md` | Present | Existing | E09 | No change | Token-based |
| Secrets and credential protection | `idea/part-04-apps-agents-security-avatar.md` | Present | Existing | E09 | No change | No secrets in code/logs |
| Module isolation | `docs/architecture/MODULE_SECURITY_STANDARD.md` | Partial | Approved | Cross-cutting | Clarify | Module boundaries |
| Policy enforcement | `docs/architecture/MODULE_SECURITY_STANDARD.md` | Partial | Approved | Central platform | Clarify | Central policy gateway |
| Network and egress restrictions | `idea/part-04-apps-agents-security-avatar.md` | Present | Existing | E09 | No change | Default-deny |
| Audit logging | `idea/part-04-apps-agents-security-avatar.md` | Present | Existing | E09 | No change | Audit records |
| Data protection | `idea/part-07-costs-data-tooling-risks.md` | Present | Existing | E09 | No change | Backups and exports |
| Backup, restoration, export, deletion | `idea/part-07-costs-data-tooling-risks.md` | Present | Existing | E04/E09 | No change | Encrypted backups |
| Security monitoring and incident handling | `docs/SKYLAR_MASTER_BLUEPRINT.md` §14 | Partial | Proposed | M14/M15 | Add | SentinelMind defensive scope |
| SentinelMind specified but not built | `idea/part-09-appendices-a-f.md` | Present | Proposed | M14 | Clarify | Mock-only, no DB/vault access |
| DevPilot read-only by default | `docs/research/devpilot/DEVPILOT_MODULE_DECISION.md` | Partial | Proposed | M12 | Clarify | No commit/merge/push/deploy |
| Storage architecture | `idea/part-07-costs-data-tooling-risks.md` | Present | Existing | E04 | No change | SQLite/PostgreSQL |
| Databases and persistence | `idea/part-07-costs-data-tooling-risks.md` | Present | Existing | E04 | No change | SQLite first |
| Local and remote execution | `idea/part-02-machine-and-tokens.md` | Present | Existing | Central platform | No change | Local-first |
| Resource management | `docs/architecture/MODULE_HARDWARE_FEASIBILITY.md` | Partial | Approved | Cross-cutting | Clarify | CPU-first, 16 GB RAM |
| CPU-first operating constraints | `setup/environment.md` | Present | Existing | Cross-cutting | No change | No CUDA |
| Deployment and operational requirements | `docs/SKYLAR_MASTER_BLUEPRINT.md` §27 | Partial | Approved | Cross-cutting | Clarify | Local process; no containers |
| Monitoring and observability | `docs/SKYLAR_MASTER_BLUEPRINT.md` §14 | Partial | Proposed | M02 | Add | Trace/eval proposed |
| Reliability and recovery | `docs/roadmap/part-08/FAILURE_ESCALATION_AND_ROLLBACK_GOVERNANCE.md` | Partial | Proposed | Cross-cutting | Add | Governance proposed |
| Six development tools | `docs/roadmap/part-08/AI_TOOL_CAPABILITY_AND_PERMISSION_MATRIX.md` | Partial | Approved | Cross-cutting | Clarify | Freebuff, Devin, Copilot, Codespaces, Antigravity, Jules |
| Absolute no-coauthor governance | `docs/roadmap/part-08/GIT_COMMIT_AND_NO_COAUTHOR_POLICY.md` | Partial | Approved | Cross-cutting | Clarify | A5 absent |
| A5 enforcement gate | `docs/roadmap/part-09/COMMIT_AND_NO_COAUTHOR_VALIDATION.md` | Missing | Unresolved | Cross-cutting | Add | A5 absent; manual commit controls |
| Reference-repository catalogue | `docs/research/reference-repositories/REFERENCE_REPOSITORY_MASTER_REGISTER.md` | Missing | Research-only | Cross-cutting | Add | 103 unique repositories |
| Eight user-starred references | `docs/reports/post-part-10/REFERENCE_REPOSITORY_RESEARCH_ASSESSMENT.md` | Missing | Research-only | Cross-cutting | Add | User interest only |
| Zphisher defensive-only restriction | `docs/research/reference-repositories/SECURITY_AND_COMPLIANCE.md` | Missing | Research-only | M14/M15 | Add | No offensive use |
| Roadmap A stabilisation | `docs/roadmap/part-04/MASTER_IMPLEMENTATION_ROADMAP.md` | Partial | Planned | Cross-cutting | Clarify | A1-A9 |
| Roadmap B modular ecosystem | `docs/roadmap/part-04/MASTER_IMPLEMENTATION_ROADMAP.md` | Partial | Planned | Cross-cutting | Clarify | Waves 0-4 |
| First production slice E03 fake-provider extraction | `docs/roadmap/part-10/FIRST_PRODUCTION_SLICE_AND_DAY_ONE_PLAN.md` | Missing | Proposed | E03 | Add | Default-off feature flag; blockers remain |
| Permanent conformance governance | `docs/SKYLAR_MASTER_BLUEPRINT.md` §38 | Missing | Approved | Cross-cutting | Add | Review at milestones |
EOF
echo written