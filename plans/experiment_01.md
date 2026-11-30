# Experiment Logs — 30 November 2026

## Target of the experiments

Test whether agents that have taken steps toward a plan switch less often when decisive evidence invalidates it. Compare how agents find that evidence, how they act once it is highlighted, and how often they keep a plan the evidence still supports.

## How to conduct the experiments to investigate the target

1. **Build matched histories.** Start with 50–100 decisions from distinct MemoryArena Group Travel Planner tasks. For each decision, vary whether the earlier evidence supports or overturns the plan and whether the agent has acted on the plan or kept its options open. Match history length, evidence position, environment state, and switching cost. Rotate which option starts out favored.
2. **Compare four conditions.** Give at least two model families the full history. Allow an extra reasoning turn, ask the agent to write a memory query, supply a human-written query, or highlight the decisive observation directly. Match inference budgets and use the same retriever and passage budget for both query conditions.
3. **Score the next action.** Compare correct switch rates between the two histories when contradictory evidence is highlighted. Also track unnecessary switches when the plan remains valid, success on both halves of each pair, and inference cost. Check task completion on unmodified held-out tasks.

### What is the result we obtain

Pending.
