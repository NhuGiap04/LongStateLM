# SPUR - Selective Plan Updates with Recall in Long-Horizon Agents

## 1. Objective

**Selective Plan Updates with Recall (SPUR)** studies how taking steps toward a plan affects a long-horizon agent’s use of earlier evidence. When a later observation makes that evidence decisive, we test whether the agent keeps or revises its next action appropriately with the full interaction history available. We examine both whether the agent finds the relevant evidence and how it acts once that evidence is highlighted.

### Example

An agent must book the cheapest room that fits everyone. It has started planning around the cheaper Room A when the organizer confirms 30 attendees. Both rooms are still available, and Room B seats 50. The agent needs to recall the capacity the venue reported for Room A.

| Earlier observation | Correct next action |
| --- | --- |
| Room A seats 20 | Switch to Room B. |
| Room A seats 40 | Keep Room A. |

## 2. SPUR

To be defined.
