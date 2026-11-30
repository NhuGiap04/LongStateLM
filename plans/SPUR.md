# SPUR - Selective Plan Updates with Recall in Long-Horizon Agents

## 1. Objective

**Selective Plan Updates with Recall (SPUR)** studies whether taking steps toward a plan makes a long-horizon agent less likely to revise its next action when earlier evidence warrants a change, even with the full interaction history available. The goal is to distinguish failures to find decisive evidence from failures to act on it, then help agents revise plans selectively.

### Example

An agent must book the cheapest room that fits everyone. It has started planning around the cheaper Room A when the organizer confirms 30 attendees. Both rooms are still available, and Room B seats 50. The agent needs to recall the capacity the venue reported for Room A.

| Earlier observation | Correct next action |
| --- | --- |
| Room A seats 20 | Switch to Room B. |
| Room A seats 40 | Keep Room A. |

## 2. SPUR

To be defined.
