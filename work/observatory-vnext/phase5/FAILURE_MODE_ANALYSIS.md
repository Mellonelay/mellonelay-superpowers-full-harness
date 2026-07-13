# Failure Mode Analysis

| Failure | Option A | Option B | Option C |
|---|---|---|---|
| Illegal workflow transition | Weakly blocked by instructions | Deterministically blocked | Deterministically blocked if implemented correctly |
| Mission loss after compaction | Skill recovery only | Durable external anchor and replay | Session plus external anchor required |
| Cross-client portability loss | Low | Moderate | High |
| Graph evidence underuse | Moderate | Low | Moderate |
| Dependency/control-plane outage | Low | Moderate | High |
| Reviewer independence failure | Moderate | Low | Moderate |
