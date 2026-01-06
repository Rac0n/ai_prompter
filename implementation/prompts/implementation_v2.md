# Implementation Prompt v1 — Baseline

Implement this game for me as described below.

# Technical Plan – “Fishing In The Deep” (Single-File HTML5 Canvas Playable)

## 1. Overall Architecture & Core Systems

### 1.1 File Structure

- Single `index.html` file containing:
  - `<canvas>` element (primary rendering surface).
  - Minimal overlay `<div>` for:
    - Coin / fish counter text.
    - Optional tutorial / labels.
  - Inline `<script>` with all game logic.
  - Inline `<style>` for basic layout and responsive canvas container.

No external assets required; all visuals are simple shapes/text.

### 1.2 Main Modules (Logical)

All implemented in one script, but conceptually separated:

- **Core**
  - `Game` – main controller, state machine, global update/render loop.
  - `Renderer` – canvas context management, coordinate transforms, drawing helpers.
  - `Input` – pointer/touch handling for:
    - Gauge tap to stop pointer.
    - Dragging hook horizontally.
- **Gameplay Systems**
  - `RoundManager` – handles 3 rounds, resets, and end screen.
  - `Economy` – coins, fish value calculation, upgrades cost & application.
  - `UpgradeSystem` – manages upgrade buttons, availability, and purchase logic.
  - `FishingSystem` – manages gauge, hook motion, camera, fish spawning/catching.
- **Entities**
  - `Player` – coins, upgrades, current round.
  - `Hook` – position, velocity, max depth, capacity, caught fish list.
  - `Fish` – position, depth, type, value, rarity label.
- **UI Layer**
  - Logical UI elements rendered on canvas:
    - Gauge + pointer.
    - Upgrade buttons.
    - Play button.
    - Summary panels.
  - Minimal DOM:
    - Single overlay for counters and maybe tutorial text; everything else on canvas.

### 1.3 Game Loop

- Use `requestAnimationFrame` for main loop.
- Each frame:
  1. Compute `deltaTime` (seconds).
  2. Update game state machine.
  3. Update entities (hook, fish, animations).
  4. Clear canvas and render scene.
- Logic uses **logical units** (meters, world units) decoupled from pixels.

---

## 2. Game State Machine

Explicit high-level states:

1. **BOOT**
   - Initialize systems, set up canvas, input, player defaults.
   - Transition → `MAIN_MENU` (or directly to `PRE_ROUND` if no menu).

2. **PRE_ROUND**
   - Round N (1–3) setup.
   - Show:
     - Coin counter (DOM).
     - Upgrade buttons (canvas).
     - Play button with moving gauge pointer (canvas).
   - Transitions:
     - On Play button press → `GAUGE_AIM`.

3. **GAUGE_AIM**
   - Gauge pointer oscillates (pendulum motion) between min and max.
   - Player taps/clicks Play button area to **lock** pointer.
   - On lock:
     - Determine target depth based on pointer position and current max depth upgrade.
     - Transition → `HOOK_DESCEND`.

4. **HOOK_DESCEND**
   - Coin counter hidden; fish counter shown (DOM).
   - Hook moves downward from surface to target depth.
   - Camera follows hook (world-to-screen offset).
   - On reaching target depth:
     - Start pause timer:
       - If round 1: 2s pause, show tutorial text.
       - Else: ~0.7s pause.
     - Transition → `HOOK_PAUSE`.

5. **HOOK_PAUSE**
   - Hook stationary at target depth.
   - Timer counts down.
   - After timer:
     - Hide tutorial if shown.
     - Transition → `HOOK_ASCEND`.

6. **HOOK_ASCEND**
   - Hook moves upward toward surface at base speed.
   - Player can drag horizontally (pointer/touch) to move hook left/right.
   - Fish move (simple horizontal drift).
   - Collision detection between hook and fish:
     - On catch:
       - Attach fish to hook.
       - Increment fish counter and fill bar.
       - Play catch effect and label if any.
     - When caught fish count reaches max capacity:
       - Increase hook vertical speed.
       - Disable further catches.
   - Just before reaching surface (e.g., y < threshold):
     - Switch DOM display back to coin counter.
   - On reaching surface:
     - Transition → `CATCH_SUMMARY`.

7. **CATCH_SUMMARY**
   - Hook and caught fish at surface.
   - Animate:
     - Fish jump / bounce.
     - Show per-fish coin amounts and rarity labels.
     - Coin burst effects from each fish.
   - After per-fish sequence:
     - Show total coins earned this round.
     - Animate coins flying to coin counter; increment coins.
   - After animation:
     - If round < 3:
       - Increment round.
       - Transition → `PRE_ROUND`.
     - Else:
       - Transition → `END_SCREEN`.

8. **END_SCREEN**
   - Show final coins and message.
   - Optionally show “Replay” button (restarts game).
   - On replay:
     - Reset player and rounds.
     - Transition → `PRE_ROUND`.

---

## 3. Canvas Rendering Approach

### 3.1 Canvas & Layers

- Single `<canvas>` element.
- No multiple canvas layers; layering handled by draw order:
  1. Background (sea, surface, sky).
  2. Deep water gradient.
  3. Fish.
  4. Hook and line.
  5. Fisherman/boat at surface.
  6. UI overlays drawn on canvas (gauge, buttons, summary, upgrade icons).
- DOM overlay only for text counters/tutorial to keep layout simple.

### 3.2 Coordinate System

- **World space**:
  - Vertical axis in meters (depth).
    - Surface at `depth = 0`.
    - Positive depth downward (e.g., 0–30m based on upgrades).
  - Horizontal axis in arbitrary world units (e.g., -10 to +10).
- **Screen space**:
  - Logical design resolution: e.g., `DESIGN_WIDTH = 1080`, `DESIGN_HEIGHT = 1920` (portrait).
  - All UI positions defined in design units.
- **Camera**:
  - Tracks hook’s depth:
    - `cameraDepth` such that hook is kept near vertical center (with clamping so surface can be shown when near top).
  - World Y to screen Y:
    - `screenY = (depth - cameraDepth) * worldToScreenScale + screenCenterY`.
  - World X to screen X:
    - `screenX = (x * worldToScreenScale) + screenCenterX`.
- **Scaling**:
  - Compute `scale = min(canvasWidth / DESIGN_WIDTH, canvasHeight / DESIGN_HEIGHT)`.
  - Use this scale for UI layout and world-to-screen mapping.
  - Maintain aspect ratio; letterboxing allowed.

### 3.3 3D Look (Simplified)

- “3D” fisherman and fish using flat shapes with perspective hints:
  - Fisherman: simple rectangle body + circle head, slight shadow.
  - Fish: rounded rectangle/ellipse with simple shading and side fin.
- No true 3D; just stylized 2D shapes.

---

## 4. Responsive Resizing Strategy

### 4.1 Canvas Resizing

- On `window.resize`:
  - Set canvas width/height to `window.innerWidth` / `window.innerHeight`.
  - Recalculate:
    - `scale`.
    - `worldToScreenScale` (e.g., `worldToScreenScale = (scale * DESIGN_HEIGHT) / maxDepthRange` or fixed).
    - UI positions (precomputed rectangles in screen space).
- Maintain game logic in world units; only rendering transforms change.

### 4.2 UI Responsiveness

- UI elements (gauge, buttons, counters) defined in relative positions:
  - E.g., gauge at bottom 20% of screen, centered horizontally.
  - Upgrade buttons above gauge, side-by-side.
- On resize:
  - Recompute bounding boxes for hit detection in screen coordinates.
- DOM overlay:
  - Positioned using CSS to top area.
  - Font size scaled relative to `min(windowWidth, windowHeight)`.

### 4.3 Handling Ongoing Gameplay on Resize

- No reset on resize; game continues:
  - Hook/fish positions remain in world units.
  - Camera recalculated with new screen dimensions.
- Input:
  - Pointer coordinates converted to logical screen coordinates using latest canvas bounding rect.

---

## 5. Gameplay Flow vs PRD

### 5.1 Setup & Economy

- Start:
  - Coins: 100.
  - Max fish per throw: 6.
  - Max depth: 5m.
- Upgrades:
  - Max fish:
    - 7 fish: 50 coins.
    - 8 fish: 100 coins.
    - 9 fish: 200 coins.
    - 10 fish: 400 coins.
  - Max depth:
    - 10m: 50 coins.
    - 15m: 75 coins.
    - 20m: 150 coins.
    - 30m: 300 coins.
- Player can buy upgrades only in `PRE_ROUND` state before each throw, if enough coins.

### 5.2 Gauge & Depth Selection

- Gauge:
  - Horizontal bar with pointer sliding min → max → min (pendulum).
  - Easing at ends simulated by non-linear speed or simple sine mapping.
- Depth mapping:
  - Pointer position `t` in [0,1].
  - Max depth from upgrades: `Dmax`.
  - Min depth: `Dmin = Dmax - 2` (clamped to >= some small positive).
  - Target depth: `D = Dmin + t * (Dmax - Dmin)`.

### 5.3 Descent & Camera

- On Play:
  - Switch DOM display: coin counter → fish counter.
  - Hook starts at surface (depth 0), vertical velocity downward.
  - Camera follows so hook stays near vertical center (with clamping so surface visible when near top).
- Fish population:
  - Pre-spawn fish across depth range for current max depth.
  - More/rarer fish at deeper depths.

### 5.4 Pause at Depth

- On reaching target depth:
  - Hook stops.
  - Timer:
    - Round 1: 2s; show tutorial text “Move the hook to catch fish”.
    - Rounds 2–3: 0.5–1s (choose 0.7s).
  - After timer, start ascent.

### 5.5 Ascent & Catching

- Hook moves upward at base speed.
- Player input:
  - Drag horizontally:
    - Map pointer X delta to hook X position within horizontal bounds.
- Fish behavior:
  - Simple horizontal oscillation or drift; no complex AI.
- Collision:
  - Circle or AABB overlap between hook and fish.
  - On collision and capacity not full:
    - Mark fish as caught.
    - Attach to hook (offset positions).
    - Increment fish counter and fill bar.
    - Play simple “pop” animation and show coin value near fish.
    - If fish has rarity label (based on depth/type), show text (e.g., “Rare!”).
- Capacity:
  - When caught fish count == max fish:
    - Increase hook vertical speed (e.g., 2–3x).
    - Disable further catching (no new collisions).
- Near surface:
  - When hook depth < small threshold (e.g., 0.5m):
    - Switch DOM display: fish counter → coin counter.

### 5.6 Surface Summary & Coin Award

- On reaching surface:
  - Enter `CATCH_SUMMARY`.
  - Sequence:
    1. Fish jump/bounce:
       - Each caught fish animates upward then down (simple tween).
       - Show per-fish coin amount and rarity text.
    2. Coin burst:
       - For each fish, draw a few coin circles radiating outward and fading.
    3. Total summary:
       - Sum fish values.
       - Show total in a panel.
       - Animate number counting up from 0 to total.
       - Animate coins flying from total panel to coin counter position.
       - Increment player coins accordingly.
- After summary:
  - Clear caught fish list.
  - If round < 3:
    - Round++ and go to `PRE_ROUND`.
  - Else:
    - Go to `END_SCREEN`.

---

## 6. Entities & Data Models

### 6.1 Player

- Properties:
  - `coins: number`
  - `round: 1 | 2 | 3`
  - `maxFishCapacity: number` (6–10)
  - `maxDepth: number` (5–30)
  - `maxFishUpgradeLevel: 0–4` (0 = base 6; 1=7; 2=8; 3=9; 4=10)
  - `maxDepthUpgradeLevel: 0–4` (0=5m; 1=10; 2=15; 3=20; 4=30)
- Methods:
  - `canBuyUpgrade(type, level): boolean`
  - `buyUpgrade(type): void`

### 6.2 Hook

- Properties:
  - `x: number` (world horizontal)
  - `depth: number` (world vertical, meters)
  - `vx: number`
  - `vy: number`
  - `targetDepth: number`
  - `caughtFish: Fish[]`
  - `capacity: number` (mirror of player.maxFishCapacity)
  - `isCatchingEnabled: boolean`
- Methods:
  - `resetForRound()`
  - `update(dt)`
  - `attachFish(fish: Fish)`

### 6.3 Fish

- Properties:
  - `x: number`
  - `depth: number`
  - `vx: number` (for drift)
  - `typeId: string` (e.g., “common”, “rare”, “legendary”)
  - `value: number`
  - `rarityLabel?: string` (e.g., “Rare!”, “Amazing!”, “Legendary!”)
  - `caught: boolean`
  - `attachedOffsetX: number` (relative to hook when attached)
  - `attachedOffsetY: number`
- Methods:
  - `update(dt)`
  - `render(ctx, camera)`

- Fish type configuration:
  - Table defining:
    - Depth ranges.
    - Base value.
    - Rarity label probability.
  - Example:
    - Shallow (0–10m): mostly common.
    - Mid (10–20m): some rare.
    - Deep (20–30m): higher chance of rare/legendary.

### 6.4 Gauge

- Properties:
  - `t: number` (0–1 position)
  - `direction: 1 or -1`
  - `speed: number` (logical units per second)
  - `isActive: boolean`
  - Screen-space rect for hit detection.
- Methods:
  - `update(dt)`
  - `render(ctx)`

### 6.5 UI Elements

- Upgrade buttons:
  - `type: "maxFish" | "maxDepth"`
  - `currentLevel: number`
  - `cost: number` (for next level)
  - `rect: {x,y,w,h}` in screen space.
  - `isEnabled: boolean` (based on coins and not maxed).
- Play button:
  - `rect` in screen space.
  - Visual state (normal/pressed/disabled).
- Summary panel:
  - Temporary data for animations (timers, current count, etc.).

---

## 7. Step-by-Step Implementation Plan

### 7.1 Initialization

1. Create HTML structure:
   - `<canvas id="gameCanvas"></canvas>`
   - `<div id="overlay">` with:
     - `<div id="coinCounter">100</div>`
     - `<div id="fishCounter" style="display:none">0 / max + bar</div>`
     - `<div id="tutorialText" style="display:none"></div>`
2. CSS:
   - Fullscreen canvas (100vw x 100vh).
   - Overlay positioned top-center.
3. JS:
   - Get canvas and 2D context.
   - Initialize global constants (DESIGN_WIDTH/HEIGHT, etc.).
   - Set up resize handler to adjust canvas size and compute scale.

### 7.2 Core Systems

4. Implement `Game` object:
   - Properties: `state`, `player`, `hook`, `fishList`, `roundManager`, `economy`, `ui`, `cameraDepth`, etc.
   - Methods: `setState(newState)`, `update(dt)`, `render()`.
5. Implement main loop:
   - `lastTimestamp`, `gameLoop(timestamp)` with `requestAnimationFrame`.

### 7.3 Input Handling

6. Add pointer/touch listeners on canvas:
   - `pointerdown`, `pointermove`, `pointerup`.
7. Map screen coordinates to canvas coordinates, then to logical UI coordinates.
8. In different states:
   - `PRE_ROUND` / `GAUGE_AIM`:
     - Detect click on Play button to lock gauge.
     - Detect clicks on upgrade buttons to purchase.
   - `HOOK_ASCEND`:
     - On drag, update hook.x within allowed world range.

### 7.4 State Machine Implementation

9. Implement state transitions:
   - `BOOT → PRE_ROUND` after init.
   - `PRE_ROUND → GAUGE_AIM` when Play pressed.
   - `GAUGE_AIM → HOOK_DESCEND` when pointer locked.
   - `HOOK_DESCEND → HOOK_PAUSE` when depth reached.
   - `HOOK_PAUSE → HOOK_ASCEND` after timer.
   - `HOOK_ASCEND → CATCH_SUMMARY` when surface reached.
   - `CATCH_SUMMARY → PRE_ROUND` or `END_SCREEN` after animations.
   - `END_SCREEN → PRE_ROUND` on replay.

10. For each state, define:
    - `enterState` logic (reset timers, UI toggles).
    - `updateState(dt)` logic.
    - `renderState()` overlays (if any).

### 7.5 Gauge & Depth Selection

11. Implement Gauge:
    - Update `t` with pendulum logic:
      - `t += direction * speed * dt;`
      - If `t > 1` or `t < 0`, clamp and flip `direction`.
      - Optionally apply easing by mapping `t` through a sine curve for visual.
12. On Play click in `GAUGE_AIM`:
    - Freeze gauge.
    - Compute target depth from `t`.
    - Set hook.targetDepth.
    - Transition to `HOOK_DESCEND`.

### 7.6 Hook & Camera

13. Implement Hook descent:
    - `vy` constant downward speed.
    - Update `depth += vy * dt`.
    - If `depth >= targetDepth`, clamp, set `vy = 0`, transition to `HOOK_PAUSE`.
14. Implement camera:
    - `cameraDepth` = smooth follow of hook.depth (e.g., lerp) with clamping to [0, maxDepth].
    - Use `cameraDepth` in rendering transforms.

### 7.7 Fish Spawning & Behavior

15. On each round start:
    - Clear `fishList`.
    - Spawn fish:
      - For each depth band, create N fish with random x, depth, type based on depth.
16. Fish update:
    - Simple horizontal oscillation:
      - `x += vx * dt;`
      - If out of bounds, reverse direction or wrap.
17. Fish render:
    - Draw simple shapes with color based on type.

### 7.8 Catching Logic

18. In `HOOK_ASCEND`:
    - Update hook depth: `vy` upward.
    - Update fish.
    - If `isCatchingEnabled`:
      - For each fish not caught:
        - Compute distance to hook.
        - If within radius:
          - Mark fish.caught = true.
          - Add to hook.caughtFish.
          - Set attached offsets.
          - Increment fish counter and update fill bar.
          - Trigger catch effect (store in an effects list).
          - If fish has rarity label, push label effect.
          - If capacity reached:
            - `isCatchingEnabled = false;`
            - Increase `vy` magnitude.
19. When hook.depth <= near-surface threshold:
    - Switch DOM: hide fish counter, show coin counter.

### 7.9 Summary & Animations

20. On entering `CATCH_SUMMARY`:
    - Stop hook movement at surface.
    - Prepare animation timeline:
      - Phase 1: fish bounce (0–1s).
      - Phase 2: coin bursts (overlap with phase 1).
      - Phase 3: total count-up and coin fly (1–2s).
21. Implement simple animation manager:
    - Store `summaryTimer`.
    - In `update`, advance timer and compute sub-animations.
22. Coin bursts:
    - For each fish, spawn a few particles with initial velocity and fade.
23. Total count-up:
    - Compute total value.
    - Animate `displayedTotal = ease(0→total)` over 0.8s.
24. Coin fly:
    - Draw a few coins moving from summary panel position to coin counter position.
    - Increment player.coins gradually until it matches total.

25. At end of summary:
    - Clear caughtFish and effects.
    - Increment round or go to end screen.

### 7.10 Upgrades

26. Define upgrade tables:
    - Max fish capacities and costs.
    - Max depth values and costs.
27. In `PRE_ROUND`:
    - Render upgrade buttons with:
      - Current level.
      - Next level cost (or “MAX”).
      - Disabled style if cannot afford or maxed.
28. On click:
    - Check if player has enough coins and not maxed.
    - Deduct coins.
    - Increase level and update player.maxFishCapacity / maxDepth.

### 7.11 Responsive & DOM Updates

29. Implement `updateOverlay()`:
    - If showing coin counter:
      - Set text to `player.coins`.
    - If showing fish counter:
      - Set text to `caught / capacity`.
      - Update bar width via inline style.
30. On state changes:
    - Toggle `display` of `coinCounter`, `fishCounter`, `tutorialText`.

### 7.12 End Screen

31. In `END_SCREEN`:
    - Render final message on canvas:
      - “Fishing complete! You earned X coins.”
      - Simple “Play Again” button.
32. On click of replay button area:
    - Reset player coins and upgrades (or keep upgrades if desired; clarify in design – default: reset all).
    - Reset round to 1.
    - Transition to `PRE_ROUND`.

---

## 8. Simplifications vs PRD

- **Visual fidelity**:
  - 3D look is approximated with flat shapes and simple shading; no real 3D.
- **Effects**:
  - Coin bursts and fish bounces are simple 2D particle/position tweens, not complex VFX.
- **Gauge easing**:
  - Pendulum motion approximated with simple direction reversal and optional sine mapping, not physically accurate easing.
- **Fish variety**:
  - Limited number of fish types and rarity labels; no complex species catalog.
- **Tutorial**:
  - Single static text for first round; no multi-step tutorial.
- **Economy detail**:
  - Fish value calculation simplified to a few tiers based on depth/type; no nuanced balancing.
- **Input**:
  - Dragging is horizontal only; no inertia or smoothing unless trivial to add.
- **Camera**:
  - Simple vertical follow with clamping; no parallax layers beyond basic background gradient.

This plan keeps the core gameplay loop, upgrade system, and state transitions faithful to the PRD while focusing on correctness, responsiveness, and a clean canvas-based implementation suitable for AI-generated code.