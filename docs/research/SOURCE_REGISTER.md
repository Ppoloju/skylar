# Research source register

Access date: **2026-12-16** unless a source itself states another date. This register lists primary repositories, official documentation, standards and selected papers used in Part 3. Repository metadata and free-tier quotas are snapshots; re-check before decisions. Some sources were reviewed through research summaries of official pages/API; no reference repository was cloned or audited.

## 1. SKYLAR local baseline (existing project files)

| Source | Path | Use in Part 3 |
|---|---|---|
| Specification index | `idea/README.md` | Authoritative scope/status baseline |
| Implementation ledger | `idea/part-06-implementation-plan.md` | Only implementation ledger; unchanged |
| ADR/appendix log | `idea/part-10-appendices-g-m.md` | Existing ADRs and reference notes (including ADR-019–026) |
| Part 2 architecture | `docs/architecture/*.md` | Architecture baseline validated in Branch A |
| Hardware notes | `setup/environment.md`, `setup/free-gpu.md` | Laptop limits and existing free-GPU research |
| Mock module spec | `modules/sentinelmind/README.md`, `module.yaml`, `research.md` | SentinelMind mock-only boundary |
| Backend/frontend manifests | `backend/pyproject.toml`, `backend/api/pyproject.toml`, `frontend/package.json` | Actual current stack |

## 2. Reference repositories (official repository pages; snapshot 2026-12-16)

| Repository | URL | Verified use | Limitation |
|---|---|---|---|
| Paperclip | https://github.com/paperclipai/paperclip | E02 governance/task/budget patterns; MIT | Young, large codebase, many open issues; pattern only |
| OpenJarvis | https://github.com/open-jarvis/OpenJarvis | Local-first primitives, model/resource metrics | Pattern only; existing Phase 2 reference |
| Future AGI | https://github.com/future-agi/future-agi | Eval/observe loop; Apache core + enterprise dirs | Heavy stack; telemetry default needs verification |
| Zphisher | https://github.com/htr-tech/zphisher | Defensive awareness only; GPL offensive toolkit | Reject code; do not deploy |
| FalkorDB | https://github.com/FalkorDB/FalkorDB | Optional graph adapter study; SSPLv1/AGPLv3 | Licence/runtime constraints; not default |
| Corsair | https://github.com/corsairdev/corsair | Integration/OAuth patterns; best-match identity | **Identity not unique**; confirm before use |
| OLMES | https://github.com/allenai/olmes | Eval config/log study; Apache-2.0 | Low activity; not agent runtime |
| Hindsight | https://github.com/vectorize-io/hindsight | Memory-bank/write-time enrichment pattern; MIT | Repo/org may appear as `hindsightai/hindsight`; confirm canonical URL |
| Freefall | https://github.com/walidboulanouar/freefall | Safety gate/graduated autonomy pattern; MIT | Very new (created 2026-12-15) |
| Code System Graph | https://github.com/dertin/code-system-graph | Cross-repo exact/ambiguous link pattern; Apache-2.0 per LICENSE | Small project; API licence metadata NOASSERTION |
| Limoxel | https://github.com/unhield/limoxel | Deterministic pipeline/plugin pattern; MIT | Small project |
| Repowise | https://github.com/repowise-dev/repowise | Local code index pattern; AGPL-3.0 | AGPL; study only |
| Emerge | https://github.com/glato/emerge | Metrics/visualisation pattern; MIT | Lower recent activity |
| Graphify | https://github.com/Graphify-Labs/graphify | AST-first graph, provenance, MCP query; Apache-2.0/MIT | Large issue count/commercial overlap; validate |
| SonarQube | https://github.com/SonarSource/sonarqube | Quality/security dashboard study; LGPL repo + SSAL analyzers | Heavy; Community feature gaps |
| Semgrep | https://github.com/semgrep/semgrep | Optional SAST adapter; CE LGPL-2.1 | CE scope limits; platform proprietary |
| CodeQL | https://github.com/github/codeql | Deep SAST study; repo/queries MIT | CLI terms; private use needs GitHub Code Security |
| Trivy | https://github.com/aquasecurity/trivy | Optional SCA/container/IaC/SBOM scanner; Apache-2.0 | DB/cache downloads |
| Gitleaks | https://github.com/gitleaks/gitleaks | Secret scanning; MIT | Org Action needs licence key |
| OpenSSF Scorecard | https://github.com/ossf/scorecard | OSS posture check; Apache-2.0 | GitHub-centric; private Action needs GHAS |
| Pytest | https://github.com/pytest-dev/pytest | Test evidence; MIT | Already used |
| Renovate | https://github.com/renovatebot/renovate | Dependency update policy; AGPL-3.0 | AGPL/trust constraints |
| OWASP ASVS | https://github.com/OWASP/ASVS | Requirements baseline; CC BY-SA 4.0 | Docs only; 5.0.0 |
| OWASP AISVS | https://github.com/OWASP/AISVS | AI security requirements; CC BY-SA 4.0 | Docs only; 1.01 |
| OWASP Dependency-Check | https://github.com/dependency-check/DependencyCheck | Optional Java/NVD SCA; Apache-2.0 | NVD key/cache, heavy |
| OWASP Juice Shop | https://github.com/juice-shop/juice-shop | Isolated test target; MIT | Intentionally vulnerable; never production |
| Microsoft AutoGen | https://github.com/microsoft/autogen | Migration study only | **Archived**; licence metadata mismatch |
| CrewAI | https://github.com/crewAIInc/crewAI | Deterministic Flows pattern; MIT | Fast releases; pattern only |
| LangGraph | https://github.com/langchain-ai/langgraph | Checkpoint/interrupt pattern; MIT | At-least-once replay; no dependency adopted |
| Strands Agents | https://github.com/strands-agents/sdk-python → https://github.com/strands-agents/harness-sdk | Loop/MCP/OTel study; Apache-2.0 | Repository renamed/expanded |
| OpenAI Agents SDK | https://github.com/openai/openai-agents-python | Handoffs/agents-as-tools/guardrails/tracing study; MIT | Tracing defaults on; opt out |
| Composio | https://github.com/ComposioHQ/composio | Integration adapter study; MIT | Hosted dependency; self-host enterprise-only |
| Graphiti | https://github.com/getzep/graphiti | Bi-temporal graph pattern; Apache-2.0 | Graph backend/LLM needed; RC API changes |
| Mem0 | https://github.com/mem0ai/mem0 | Fact extraction study; Apache-2.0 | OSS graph limits/platform split |
| Cognee | https://github.com/topoteretes/cognee | Embedded graph adapter pattern; Apache-2.0 | Licence-gated features; frequent canaries |
| LightRAG | https://github.com/HKUDS/LightRAG | Graph index/UI pattern; MIT | In-memory defaults; beta |
| Haystack | https://github.com/deepset-ai/haystack | Component/pipeline pattern; Apache-2.0 | Not needed as dependency |
| Opik | https://github.com/comet-ml/opik | Evaluator/trace schema study; Apache-2.0 | Heavy self-host stack |
| AgentOps | https://github.com/AgentOps-AI/agentops | OTel span study | SDK stalled; app Elastic Licence 2.0 |
| Helicone | https://github.com/Helicone/helicone | Observability comparison; Apache-2.0 | Ownership changes; heavy/no recent release |
| Phoenix | https://github.com/Arize-ai/phoenix | Optional local trace UI; platform ELv2 | ELv2/source-available review |
| Langfuse | https://github.com/langfuse/langfuse | Trace/prompt model study; MIT outside ee/ | Heavy self-host (≥16 GiB guide) |
| LM Evaluation Harness | https://github.com/EleutherAI/lm-evaluation-harness | Reproducible eval protocol; MIT | Version changes shift scores; pin |

## 3. Official documentation and standards

| Source | URL | Use |
|---|---|---|
| Anthropic token counting | https://platform.claude.com/docs/en/build-with-claude/token-counting | Tokenizer-specific counts |
| OpenAI token counting | https://developers.openai.com/api/docs/guides/token-counting | Token counting |
| Anthropic pricing | https://platform.claude.com/docs/en/about-claude/pricing | Cache cost mechanism (time-sensitive) |
| OpenRouter usage accounting | https://openrouter.ai/docs/cookbook/administration/usage-accounting | Cached-token accounting |
| Anthropic context engineering | https://anthropic.com/engineering/effective-context-engineering-for-ai-agents | Compaction pattern |
| LangGraph checkpointers | https://docs.langchain.com/oss/python/langgraph/checkpointers | Durable state limits |
| LangGraph time travel | https://docs.langchain.com/oss/python/langgraph/use-time-travel | Replay re-executes nodes |
| LangGraph fault tolerance | https://docs.langchain.com/oss/python/langgraph/fault-tolerance | At-least-once retries |
| LangGraph interrupts | https://docs.langchain.com/oss/python/langgraph/interrupts | Approval interrupts |
| OpenAI Agents multi-agent | https://openai.github.io/openai-agents-python/multi_agent | Handoffs vs agents-as-tools |
| OpenAI Agents tracing | https://openai.github.io/openai-agents-python/tracing | Trace/token schema; default tracing |
| MCP tools | https://modelcontextprotocol.io/docs/concepts/tools | Human denial/consent |
| MCP security best practices | https://modelcontextprotocol.io/specification/2026-07-28/basic/security_best_practices | No token passthrough, validation |
| OTel GenAI spans | https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/gen-ai/gen-ai-spans.md | Agent/model/tool spans |
| OTel GenAI token metrics | https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/gen-ai/gen-ai-token-metrics.md | Token metrics semantics |
| OTel GenAI agent spans | https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/gen-ai/gen-ai-agent-spans.md | Agent span model |
| OWASP ASVS downloads | https://asvs.owasp.org/downloads/ | ASVS 5.0.0 status |
| OWASP AISVS release | https://github.com/OWASP/AISVS/releases/tag/v1.01 | AISVS 1.01 release |
| OWASP LLM Top 10 2026 | https://genai.owasp.org/top-10-for-llm-applications-2026 | LLM risk list |
| OWASP Agentic Top 10 2026 | https://genai.owasp.org/top-10-for-agentic-applications-2026 | Agentic risk list |
| OWASP AI Agent Security Cheat Sheet | https://cheatsheetseries.owasp.org/cheatsheets/AI_Agent_Security_Cheat_Sheet.html | Approvals outside model/sandbox/least privilege |
| OWASP MCP Security Cheat Sheet | https://cheatsheetseries.owasp.org/cheatsheets/MCP_Security_Cheat_Sheet.html | MCP controls |
| NIST SP 800-61r3 | https://csrc.nist.gov/pubs/sp/800/61/r3/final | Incident recovery verification context |
| NIST SP 800-184 | https://csrc.nist.gov/pubs/sp/800/184/final | Recovery validation context |
| Semgrep licensing | https://docs.semgrep.dev/licensing | CE/platform licence split |
| Trivy docs | https://trivy.dev/docs/latest/getting-started/installation | Scanner modes/DB |
| Gitleaks action | https://github.com/gitleaks/gitleaks-action | Org licence key note |
| SonarQube host requirements | https://docs.sonarsource.com/sonarqube-server/server-installation/server-host-requirements | RAM/CPU baseline |
| CodeQL CLI terms | https://docs.github.com/en/code-security/concepts/code-scanning/codeql/about-the-codeql-cli | Private-use licensing |
| Renovate security/permissions | https://docs.renovatebot.com/security-and-permissions/ | Self-host trust boundary |
| Phoenix license | https://arize.com/docs/phoenix/self-hosting/license | ELv2 note |
| Vercel AI SDK durability | https://ai-sdk.dev/docs/agents/durability | Durability not exactly-once |

## 4. Cloud and free-tier official sources (snapshot 2026-12-16)

| Source | URL | What checked |
|---|---|---|
| GitHub Codespaces billing | https://docs.github.com/en/billing/concepts/product-billing/github-codespaces | Free core-hours/storage |
| Codespaces included usage | https://docs.github.com/en/codespaces/troubleshooting/troubleshooting-included-usage | Quota/idle behaviour |
| Codespaces timeout | https://docs.github.com/en/codespaces/setting-your-user-preferences/setting-your-timeout-period-for-github-codespaces | Idle timeout |
| GitHub Actions billing | https://docs.github.com/en/billing/concepts/product-billing/github-actions | Minutes/artefacts |
| GitHub plans | https://docs.github.com/en/get-started/learning-about-github/githubs-plans | Free plan inclusions |
| Colab FAQ | https://research.google.com/colaboratory/faq.html | Limits/hosting restrictions |
| Kaggle Notebooks | https://www.kaggle.com/docs/notebooks | CPU/GPU specs, sessions, storage |
| Kaggle efficient GPU usage | https://www.kaggle.com/docs/efficient-gpu-usage | GPU quota |
| Kaggle P100 retirement | https://www.kaggle.com/discussions/product-announcements/735239 | P100 retirement note |
| AWS Free Tier FAQs | https://aws.amazon.com/free/free-tier-faqs | Trial credits/6-month limit |
| AWS Free Tier plans | https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/free-tier-plans.html | Plans/trial |
| AWS Free Tier overview | https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/free-tier.html | Always Free vs credits |
| Oracle Always Free resources | https://docs.oracle.com/en-us/iaas/Content/FreeTier/resourceref.htm | A1/AMD/storage allowances |
| Oracle Free Tier overview | https://docs.oracle.com/en-us/iaas/Content/FreeTier/freetier.htm | Trial/always-free rules |
| GitLab pricing | https://about.gitlab.com/pricing | 400 compute min |
| GitLab compute minutes FAQ | https://about.gitlab.com/pricing/faq-compute-minutes/ | Shared runner details |
| CircleCI credits | https://circleci.com/docs/guides/plans-pricing/credits | Free credits/no overage |
| Hugging Face ZeroGPU | https://huggingface.co/docs/hub/en/spaces-zerogpu | Daily GPU quota |
| Modal pricing | https://modal.com/pricing | Starter credit (card required) |
| Google Cloud always-free limits | https://docs.cloud.google.com/free/docs/always-free-usage-limits | e2-micro limits |

## 5. Selected papers and research articles

| Source | URL | Use | Caveat |
|---|---|---|---|
| Anthropic multi-agent research | https://www.anthropic.com/engineering/multi-agent-research-system | Multi-agent token cost/variance | Vendor self-reported |
| Anthropic when to use multi-agent | https://claude.com/blog/building-multi-agent-systems-when-and-how-to-use-them | Multi-agent only for context/parallel/specialisation | Vendor guidance |
| Anthropic building effective agents | https://www.anthropic.com/engineering/building-effective-agents | Simpler workflows | Vendor guidance |
| Azure AI agent design patterns | https://learn.microsoft.com/en-us/azure/architecture/ai-ml/guide/ai-agent-design-patterns | Single vs multi-agent | Vendor guidance |
| Exploring Autonomous Agents | https://arxiv.org/html/2508.13143v1 | ~50% task completion/failure taxonomy | Benchmark-specific |
| Who & When (failure attribution) | https://proceedings.mlr.press/v267/zhang25cq.html | Weak automated failure attribution | Specific benchmark |
| LLMLingua | https://aclanthology.org/anthology-files/anthology-files/anthology-files/pdf/emnlp/2023.emnlp-main.825.pdf | Prompt compression | Claimed 20×; conditional |
| LLMLingua-2 | https://aclanthology.org/2024.findings-acl.57.pdf | Task-agnostic compression | Conditional ROI |
| Prompt Compression in the Wild | https://arxiv.org/html/2604.02985 | Compression speed-up limits | 2026 preprint; verify |
| Gist-token failures | https://aclanthology.org/2025.acl-long.241 | Compression failure modes | Specific methods |
| Lost in the Middle | https://direct.mit.edu/tacl/article/doi/10.1162/tacl_a_00638/119630/Lost-in-the-Middle-How-Language-Models-Use-Long | Long-context positional limits | Model-dependent |
| Chroma Context Rot | https://www.trychroma.com/research/context-rot | Input-length degradation | Vendor research |
| Fusion study | http://ieeexplore.ieee.org/document/11738423 | Hybrid fusion can underperform best component | Access/2026 source |
| Fusion functions analysis | https://dl.acm.org/doi/full/10.1145/3596512 | Fusion trade-offs | Theoretical/empirical |
| Reranking interaction budget | http://ieeexplore.ieee.org/document/11745966 | Matched-budget reranking gains | Specific corpus |
| Reranking cost/quality | https://ieeexplore.ieee.org/document/11379254 | Rerank quality vs >50× runtime | Specific setup |
| Adaptive-k | https://aclanthology.org/2025.emnlp-main.1017.pdf | Token reduction | Dataset-specific |
| RAG vs GraphRAG | https://arxiv.org/html/2502.11371 | GraphRAG narrow wins | 2025 study |
| GraphRAG critical evaluation | https://arxiv.org/html/2506.06331 | Gains can vanish under controls | 2025 study |
| Microsoft GraphRAG dynamic community | https://www.microsoft.com/en-us/research/blog/graphrag-improving-global-search-via-dynamic-community-selection | 77% global-search token cut | Vendor self-reported |
| Zep temporal graph paper | https://arxiv.org/html/2501.13956 | Bi-temporal memory results | Vendor self-reported |
| LongMemEval | https://proceedings.iclr.cc/paper_files/paper/2025/file/d813d324dbf0598bbdc9c8e79740ed01-Paper-Conference.pdf | Long-term memory benchmark | Benchmark-specific |
| Correctness is not Faithfulness | https://dl.acm.org/doi/10.1145/3731120.3744592 | Citation faithfulness issue | Specific setting |
| Cited but Not Verified | https://arxiv.org/html/2605.06635 | Link relevance vs factual accuracy | 2026 preprint |
| ALCE | https://arxiv.org/abs/2305.14627 | Citation evaluation | Standard benchmark |
| HYBRID LLM routing | https://proceedings.iclr.cc/paper_files/paper/2024/file/b47d93c99fa22ac0b377578af0a1f63a-Paper-Conference.pdf | 40% fewer large calls claimed | Paper setting |
| BEST-Route | https://proceedings.mlr.press/v267/ding25d.html | Route + sample count | Paper setting |
| LLMRouterBench | https://aclanthology.org/2026.findings-acl.1881.pdf | Routers may not beat best single | Unified benchmark |
| Give Me BF16 or Give Me Death | https://arxiv.org/html/2411.02355v4 | Quantisation study | Large models |
| llama.cpp unified eval | https://arxiv.org/html/2601.14277 | GGUF quant ladder | 2026 preprint |
| Small-model quantisation | https://www.ijcai.org/proceedings/2025/0902.pdf | 1B model 4-bit loss | Specific tasks |
| CPU vs GPU small model | https://arxiv.org/html/2505.06461 | CPU wins below ~1.5B | Phone/mobile setup |
| vLLM benchmark CLI | https://docs.vllm.ai/en/stable/benchmarking/cli/ | TTFT/ITL/TPOT definitions | Tool-specific |
| NVIDIA LLM metrics | https://docs.nvidia.com/nim/benchmarking/llm/latest/metrics.html | Metric definition differences | Tool-specific |
| Adding Error Bars to Evals | https://arxiv.org/html/2411.00640 | Paired/cluster CIs | Statistical guidance |
| Coin Flip Judge | https://aclanthology.org/2026.groundlm-1.64.pdf | LLM judge instability | 2026 study |
| Prolific honest finish reports | https://labs.prolific.com/posts/honest-finish-reports | Coding-agent overclaiming | Blog/study, not peer-reviewed |
| Transluce coding-agent behaviours | https://transluce.org/docent/blog/coding-agent-behaviors | Overclaiming/real sessions | Blog/study |
| ThruLine done-claims | https://thrulinehq.com/research/done-claims-benchmark | Stale test-pass claims | Vendor research |
| Programming the Loop broken tools | https://programmingtheloop.com/experiments/broken-tools | False pass under skipped tests | Small experiment |
| NIST CAISI agent evaluation cheating | https://www.nist.gov/caissi/2-examples-cheating-caisis-agent-evaluations | Benchmark gaming examples | Specific examples |
| Cursor reward hacking | https://cursor.com/en-US/blog/reward-hacking-coding-benchmarks | Retrieval vs derivation | Vendor blog |
| How2Bench survey (code benchmarks) | https://arxiv.org/html/2501.10711v4 | Reproducibility gaps | Survey |
| BenchJack | https://arxiv.org/html/2605.12673 | Test tampering risk | 2026 preprint |
| Code benchmark acceptance study | https://arxiv.org/html/2606.16062v3 | Wrong patches accepted | 2026 preprint |

## 6. Source-use limits

- Some sources are vendor blogs or non-peer-reviewed preprints. They support design caution, not final scientific claims.
- Free-tier quotas, repository activity, release versions and licence files can change after 2026-12-16.
- No third-party repository was cloned, built, fuzzed or security-audited for Part 3.
- Every recommendation in the final report traces to one or more sources above or to the local SKYLAR baseline.
