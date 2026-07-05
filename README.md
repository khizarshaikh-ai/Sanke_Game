# Neon Serpent Protocol

A retro-futuristic, neon-themed snake game developed using Python and Pygame. The project features fluid screen-resizing adjustments, modular object-oriented states, an isolated sidebar UI dashboard, and a real-time pathfinding analysis system styled as an AI Coach.

## Features
* **Adaptive Grid Resolution:** Dynamically recalibrates grid matrices and dimensions upon window resize events without breaking boundary accuracy.
* **Dual-Serpent Protocol:** Native single-player solomode or side-by-side multiplayer local co-op.
* **Anti-Self-Turn Validation Buffers:** Input filtering prevents accidental self-collisions when switching directions too quickly.
* **Ghost Mode Power-ups:** Temporal intangibility mechanics enabling boundary-wrapping shortcuts.
* **Real-time AI Coach Engine:** Passive text analysis system providing axis alignment updates and emergency evasive maneuver alerts.

## Interface & Color Schemes
The system utilizes a custom high-contrast cyberpunk color configuration:
* **Cyber Pink (`#FF0052`):** Primary Food Nodes and Warning UI elements.
* **Volt Yellow (`#FFD400`):** Power-ups and State alerts.
* **Matrix Green (`#00C68D`):** Active AI Coach telemetry text.
* **Neon Blue (`#0055DA`):** Static Grid Obstacles and Divider borders.

## Control Configurations

### Navigation (Menu Setup)
* `[A]` - Cycle Player 1 Color Skin
* `[L]` - Cycle Player 2 Color Skin
* `[M]` - Toggle Game Mode (Single Player / Co-Op)
* `[ENTER]` - Initialize Connection & Start Match
* `[ESC]` - Return to Main Menu (from Game Over Screen)

### Tactical Movement (Gameplay)
| Direction | Player 1 Controls | Player 2 Controls |
|:---|:---|:---|
| **UP** | `W` | `ARROW_UP` |
| **DOWN** | `S` | `ARROW_DOWN` |
| **LEFT** | `A` | `ARROW_LEFT` |
| **RIGHT** | `D` | `ARROW_RIGHT` |

## Installation & Setup

1. **Clone the Repository:**
   ```bash
   git clone [https://github.com/YOUR-USERNAME/neon-serpent-game.git](https://github.com/YOUR-USERNAME/neon-serpent-game.git)
   cd neon-serpent-game