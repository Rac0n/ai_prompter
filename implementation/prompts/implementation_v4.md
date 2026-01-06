# Implementation Prompt v1 — Baseline

Implement this game for me as described below.


## Technical Implementation Plan – “Fishing In The Deep” (Single HTML File)

---

### 1. Overall Architecture & Core Systems

**Architecture style**

- Single self-contained HTML file:
  - Inline `<style>` for all CSS.
  - Inline `<script>` for all JS.
  - No external assets; use CSS shapes, gradients, and simple SVG-like DOM for visuals.
- Rendering:
  - DOM-based with CSS 3D transforms (`transform: translate3d/scale/rotate`) to create pseudo-3D depth.
  - All dynamic elements (boat, character, rod, line, hook, fish, UI) are DOM nodes.
- Core systems (modules in JS, but all in one file):
  - `StateMachine` – handles high-level game states.
  - `World` – manages world coordinate system, camera, and mapping to DOM.
  - `Entities` – fish, hook, boat, rod, UI elements.
  - `DepthGauge` – semi-circular pendulum and depth selection logic.
  - `FishingController` – manages descent/ascent, line length, hook control.
  - `CollisionSystem` – fish–hook collision detection and attachment.
  - `Economy` – coins, fish counts, upgrades, and round progression.
  - `AnimationLoop` – `requestAnimationFrame` loop for updates and rendering.

---

### 2. Fullscreen Layout Strategy

- Root container:
  - `<div id="game-root">` sized with:
    - `position: fixed; top: 0; left: 0; width: 100vw; height: 100vh; overflow: hidden;`
  - Background: vertical gradient (sky → water).
- Layers:
  - `#world-layer` – main 3D world (boat, water surface, hook, fish).
  - `#ui-layer` – HUD (coins, fish counter, upgrades, depth gauge, tutorial text, end summary).
  - `#overlay-layer` – temporary overlays (titles like “rare!”, “move the hook to catch fish”).
- Responsive:
  - Use a fixed logical world aspect (e.g., 9:16 portrait) and scale to fit viewport:
    - Compute `scale = min(window.innerWidth / baseWidth, window.innerHeight / baseHeight)`.
    - Apply `transform: translate(-50%, -50%) scale(scale)` to a centered `#world-viewport`.
  - All world coordinates are in this logical coordinate system; DOM transforms map them.

---

### 3. World-to-DOM Coordinate Mapping

**Logical world coordinates**

- Use a 2D world with:
  - `x` in range `[-W/2, W/2]` (e.g., `[-200, 200]`).
  - `y` increasing downward from surface: `0` at water surface, positive going deeper.
- Camera:
  - Camera has a `cameraY` (world y) that defines what depth is centered in the viewport.
  - Viewport height in world units: `worldHeight` (e.g., 400 units).
- Mapping to DOM:
  - `screenX = centerX + x` (centerX is half of baseWidth).
  - `screenY = centerY + (y - cameraY)` where `centerY` is half of baseHeight.
  - Then apply CSS transform:
    - `transform: translate3d(screenXpx, screenYpx, zpx) scale(scaleFactor)`.
- Depth (pseudo-3D z):
  - Use `z` primarily for layering and subtle scale:
    - `scaleFactor = 1 - (z * depthScale)` (small factor like 0.02).
    - `z` is not a full 3D world; it’s a visual hint (e.g., fish slightly “behind” hook).

---

### 4. Pseudo-3D Depth Representation Strategy

- Boat & character:
  - Positioned at top of water, always above surface:
    - Boat hull: flat rectangle with gradient.
    - Character: simple stacked shapes (body, head, arms).
    - Rod: thin rotated rectangle extending from character’s hands.
- Water:
  - Surface: horizontal band at `y=0` with wave-like gradient.
  - Below: darker gradient to imply depth.
- Pseudo-3D:
  - Use perspective on `#world-layer`:
    - `perspective: 800px; transform-style: preserve-3d;`
  - Slight rotations:
    - Boat: `rotateX(5deg)` to give a tilt.
    - Fish: `rotateY` oscillation to simulate swimming.
  - Scale by depth:
    - Deeper fish slightly smaller/darker.
- No real 3D models; everything is rectangles/circles with transforms.

---

### 5. Depth Gauge System (Semi-Circular Pendulum)

**Visual design**

- Gauge container near bottom center in UI:
  - Semi-circle arc (CSS border-radius or pseudo-element).
  - Labels:
    - “MIN” at left end.
    - Numeric labels for min depth and max depth (e.g., “2m”, “5m”).
- Pointer:
  - Small circle or triangular indicator moving along the arc.
  - Angle range: e.g., from -90° (left) to +90° (right).
  - Pendulum motion: min → max → min continuously.

**Depth mapping**

- Game depth:
  - `maxDepth` from upgrades (5m, 10m, 15m, 20m, 30m).
  - `minDepth = maxDepth - 3m` (PRD says 2m but instructions say 3m; we follow instructions here and note in simplifications).
- Angle to depth:
  - `t = (angle - minAngle) / (maxAngle - minAngle)` in [0,1].
  - `selectedDepth = minDepth + t * (maxDepth - minDepth)`.
- Pendulum motion:
  - Use time-based easing:
    - Maintain `pendulumPhase` in [0,1] that goes back and forth.
    - Use `sin` or `easeInOut` to smooth at ends.
  - Direction toggles when reaching ends.

**Interaction**

- Play button integrated:
  - Button sits at center bottom of gauge.
  - On click:
    - Freeze pointer (stop pendulum).
    - Compute `selectedDepth`.
    - Transition to fishing descent state.
- Gauge visibility:
  - Visible in idle/upgrade states.
  - Hidden during active fishing.

---

### 6. Boat, Character, Rod, Line, and Hook Hierarchy

**DOM hierarchy**

- `#world-layer`
  - `#water-surface`
  - `#boat`
    - `#character`
      - `#rod`
        - `#rod-tip` (invisible anchor element)
  - `#line` (separate element, but logically anchored to rod-tip)
  - `#hook`

**Positioning & origin correctness**

- Rod tip:
  - `#rod` is a rotated rectangle.
  - `#rod-tip` is positioned at the visual end of the rod (e.g., right end).
  - Compute rod tip world position:
    - Base position: boat position + offset for character’s hands.
    - Apply rod rotation to get tip offset.
  - For simplicity, we can keep rod static (fixed angle) and precompute rod tip offset in world units, then:
    - `rodTipWorldX = boatX + rodTipOffsetX`.
    - `rodTipWorldY = surfaceY + rodTipOffsetY` (slightly above water).
- Fishing line:
  - Always originates from rod tip.
  - Line length `lineLength` in world units.
  - Hook position:
    - `hookX = rodTipWorldX + horizontalOffset` (player-controlled during ascent).
    - `hookY = rodTipWorldY + lineLength`.
  - `#line` DOM:
    - Use a thin vertical rectangle or use CSS `transform-origin: top center;`:
      - Position at rod tip screen coordinates.
      - Set height = `lineLength` mapped to pixels.
      - Rotate slightly if hookX differs from rodTipX (optional).
- Hook:
  - Simple U-shaped or triangular element.
  - Positioned at `(hookX, hookY)` in world coordinates via transform.

---

### 7. Fish Spawning and Movement Logic

**Fish data model**

- Each fish:
  - `id`
  - `x`, `y`, `z` (world coordinates; z for pseudo-3D layering).
  - `depthBand` (e.g., shallow, mid, deep) for rarity.
  - `speedX` (horizontal swim speed).
  - `direction` (+1 right, -1 left).
  - `value` (coins).
  - `rarityTag` (null / "rare" / "amazing" / "legendary").
  - `caught` (bool).
  - `domElement` reference.

**Spawning**

- Spawn fish per “layer” of depth:
  - When starting a round or when camera moves deeper, ensure enough fish exist in the vertical range of interest (0 to maxDepth).
  - Pre-generate fish at random depths between 0 and `maxDepth` (in world meters mapped to world units).
- Distribution:
  - Shallow (0–5m): common, low value.
  - Mid (5–15m): mix, some rare.
  - Deep (15m+): higher chance of rare/legendary, higher value.
- Horizontal placement:
  - Random `x` within world bounds (e.g., [-180, 180]).
  - Random direction; if near left edge, direction = right, etc.

**Movement**

- Update each frame:
  - `x += speedX * direction * dt`.
  - If reaching world bounds, flip direction and optionally mirror sprite (via `scaleX(-1)`).
  - Slight vertical bobbing:
    - `y += sin(time * bobSpeed + phase) * bobAmplitude` (small).
- Visibility:
  - Only fish within camera vertical range are visible; others can be hidden or left off-screen.

---

### 8. Collision Detection & Fish Attachment Logic

**Collision conditions (strict, non-automatic)**

- Only during ascent and only if:
  - `currentCaughtFishCount < maxFish`.
  - Hook is not in “fast return” mode.
- Horizontal overlap:
  - Treat hook as a vertical line or small rectangle:
    - Hook bounding box: `[hookX - hookWidth/2, hookX + hookWidth/2]`.
    - Fish bounding box: `[fishX - fishWidth/2, fishX + fishWidth/2]`.
  - Overlap if intervals intersect.
- Vertical overlap:
  - Define capture zone around hook:
    - `hookY ± captureRadius` (e.g., ±10 world units).
  - Overlap if `abs(fishY - hookY) <= captureRadius`.
- Once collision detected:
  - Mark fish `caught = true`.
  - Remove from collision pool.
  - Attach to hook.

**Fish attachment**

- Visual stacking:
  - Maintain an array `caughtFishList` in order of capture.
  - Each fish’s attached position:
    - `attachOffsetY = -index * fishStackSpacing` (stack upwards along line).
    - `attachOffsetX` small jitter for visual variety.
  - During rendering:
    - If `caught`:
      - Position fish DOM relative to hook position:
        - `fishX = hookX + attachOffsetX`.
        - `fishY = hookY + attachOffsetY`.
- Effects:
  - On catch:
    - Brief scale/bounce animation on fish.
    - Floating text showing value and rarity tag (if any).
- Max fish behavior:
  - When `caughtFishList.length >= maxFish`:
    - Immediately switch hook to “fast ascent” speed.
    - Disable further collision checks (or early-return).

---

### 9. State Machine & Gameplay Flow

**High-level states**

1. `BOOT` – initial setup, layout, and default values.
2. `IDLE` – player sees boat, coins, upgrade buttons, depth gauge with pendulum.
3. `DEPTH_SELECTION` – pointer moving; waiting for Play click (can be merged with IDLE).
4. `DESCENT` – hook moving down to selected depth, camera follows.
5. `BOTTOM_PAUSE` – short pause at selected depth (longer for first round with tutorial).
6. `ASCENT` – hook moving up, player can drag horizontally, collisions active.
7. `ASCENT_FAST` – after max fish reached, faster ascent, collisions disabled.
8. `SURFACE_SUMMARY` – hook at surface, fish animation, coin burst, total summary, coin counter update.
9. `ROUND_END` – check if 3 rounds done:
   - If <3: go back to `IDLE` with updated coins/upgrades.
   - If 3: go to `END_SCREEN`.
10. `END_SCREEN` – final summary, CTA or replay prompt.

**State transitions**

- `BOOT → IDLE` after initial layout.
- `IDLE → DESCENT` when Play clicked (depth locked).
- `DESCENT → BOTTOM_PAUSE` when hook reaches target depth.
- `BOTTOM_PAUSE → ASCENT` after delay (and tutorial display on first round).
- `ASCENT → ASCENT_FAST` when max fish reached.
- `ASCENT` or `ASCENT_FAST → SURFACE_SUMMARY` when hook reaches surface.
- `SURFACE_SUMMARY → ROUND_END` after all animations.
- `ROUND_END → IDLE` or `END_SCREEN` based on round count.

---

### 10. Entities & Data Models

**Global game state**

- `coins` (number, start 100).
- `roundIndex` (1–3).
- `maxFish` (start 6).
- `maxDepth` (start 5).
- `selectedDepth` (per throw).
- `currentFishCount` (caught this throw).
- `fishCapacity` (same as `maxFish`).
- `isFirstRound` (bool).

**Upgrade data**

- Max fish upgrade tiers:
  - `[ {value:7, cost:50}, {value:8, cost:100}, {value:9, cost:200}, {value:10, cost:400} ]`.
- Max depth upgrade tiers:
  - `[ {value:10, cost:50}, {value:15, cost:75}, {value:20, cost:150}, {value:30, cost:300} ]`.
- Track current tier index for each.

**Hook & line**

- `rodTipX`, `rodTipY` (world).
- `hookX`, `hookY` (world).
- `lineLength` (world units).
- `hookHorizontalOffset` (player-controlled).
- `hookState` (`idle`, `descending`, `ascending`, `ascendingFast`).
- `targetDepth` (world y corresponding to selectedDepth).

**Fish**

- As described in section 7.

**Camera**

- `cameraY` (world y).
- `cameraTargetY` (for smooth following).
- `cameraMode` (`surfaceFollow`, `hookFollow`).

**UI**

- `coinCounterValue` (displayed).
- `fishCounterValue` (displayed).
- `fishCounterFill` (0–1).
- `depthGaugeAngle`, `pendulumDirection`.
- Flags for showing/hiding tutorial, rarity labels, etc.

---

### 11. Step-by-Step Implementation Plan (Optimized for AI Code Generation)

1. **HTML skeleton**
   - Create root containers:
     - `#game-root`, `#world-viewport`, `#world-layer`, `#ui-layer`, `#overlay-layer`.
   - Add placeholders for:
     - Boat, character, rod, rod-tip.
     - Line and hook elements.
     - Coin counter, fish counter, upgrade buttons, depth gauge, play button.
     - Tutorial text and summary panel.

2. **Base CSS**
   - Fullscreen root styling.
   - World viewport with fixed logical size and center scaling.
   - Basic look for:
     - Boat, character, rod, hook, fish (simple shapes).
     - Water surface and background gradient.
     - UI panels and buttons.
   - 3D settings:
     - `#world-layer { perspective: 800px; transform-style: preserve-3d; }`.

3. **Initialization JS**
   - Define constants:
     - Base world dimensions, timing constants, speeds, capture radius, etc.
   - Create global state objects:
     - `gameState`, `hookState`, `cameraState`, `upgradeState`, arrays for `fishList`, `caughtFishList`.
   - Query and cache DOM elements.

4. **Layout & resize handling**
   - Implement `updateViewportScale()`:
     - Compute scale based on window size and base dimensions.
     - Apply transform to `#world-viewport`.
   - Attach `resize` event listener.

5. **Boat, character, rod, and rod-tip positioning**
   - Place boat at top of water:
     - Set world position for boat (x=0, y slightly above 0).
   - Define rod geometry:
     - Fixed angle and length.
     - Compute rod-tip offset in world units.
   - Compute `rodTipX`, `rodTipY` from boat position.
   - Position DOM elements using world-to-screen mapping.

6. **Hook & line system**
   - Initialize `hookX = rodTipX`, `hookY = rodTipY`.
   - Implement function `updateHookPositionFromLine()`:
     - `hookY = rodTipY + lineLength`.
     - `hookX = rodTipX + hookHorizontalOffset`.
   - Implement `renderLine()`:
     - Position line DOM at rod tip.
     - Set height proportional to `lineLength`.
     - Optionally rotate towards hook if horizontal offset is non-zero.
   - Implement `renderHook()` using world-to-screen mapping.

7. **Depth gauge & pendulum**
   - Build semi-circle gauge DOM:
     - Arc, labels, pointer, Play button.
   - Implement `updatePendulum(dt)`:
     - Update phase and angle with easing.
     - Apply angle to pointer via CSS transform.
   - Implement `angleToDepth(angle)`:
     - Map angle to [minDepth, maxDepth].
   - Play button click handler:
     - Freeze pendulum (stop updating).
     - Compute `selectedDepth`.
     - Convert `selectedDepth` (meters) to world units for `targetDepthY`.
     - Switch state to `DESCENT`.

8. **Fish system**
   - Implement `spawnFishForRound()`:
     - Clear existing fish.
     - Generate fish at random depths up to current `maxDepth`.
     - Assign rarity based on depth.
     - Create DOM elements and store references.
   - Implement `updateFish(dt)`:
     - Move fish horizontally, bounce at edges.
     - Apply bobbing.
     - Render each fish via world-to-screen mapping.

9. **Camera system**
   - Implement `updateCamera(dt)`:
     - In `DESCENT` and `ASCENT`, set `cameraTargetY` to follow hookY but clamp so surface is visible when near top.
     - Smoothly interpolate `cameraY` towards `cameraTargetY`.
   - Apply camera offset in world-to-screen mapping.

10. **Descent logic**
    - On entering `DESCENT`:
      - Set `lineLength = 0`.
      - `hookHorizontalOffset = 0`.
      - `currentFishCount = 0`, `caughtFishList = []`.
      - Switch UI: hide coin counter, show fish counter (0, empty fill).
    - In update loop:
      - Increase `lineLength` at `descentSpeed * dt` until `hookY` reaches `targetDepthY`.
      - Update hook and line positions.
      - Update camera.
      - When reached target depth:
        - Switch to `BOTTOM_PAUSE`.

11. **Bottom pause & tutorial**
    - On entering `BOTTOM_PAUSE`:
      - Start timer (0.5–1s; 2s if first round).
      - If first round:
        - Show overlay text “Move the hook to catch fish”.
    - In update:
      - Decrement timer.
      - When timer <= 0:
        - Hide tutorial text.
        - Switch to `ASCENT`.

12. **Ascent & player control**
    - On entering `ASCENT`:
      - Set ascent speed (slower than fast mode).
      - Enable pointer/touch input for horizontal control:
        - On pointer down/move:
          - Map pointer x to world x within bounds.
          - Set `hookHorizontalOffset = clamp(targetX - rodTipX, min, max)`.
    - In update:
      - Decrease `lineLength` at `ascentSpeed * dt`.
      - Update hook position.
      - Update camera.
      - Call collision detection.

13. **Collision detection & fish attachment**
    - Implement `checkCollisions()`:
      - If `currentFishCount >= maxFish` or state not `ASCENT`, return.
      - For each fish where `!caught`:
        - Compute horizontal and vertical overlap with hook.
        - If overlapping:
          - `caught = true`.
          - Add to `caughtFishList`.
          - Increment `currentFishCount`.
          - Update fish counter UI and fill.
          - Trigger catch effect (bounce, floating text).
          - If `currentFishCount >= maxFish`:
            - Switch to `ASCENT_FAST`.
            - Break loop.
    - In render:
      - For caught fish:
        - Position relative to hook using stack offsets.

14. **Fast ascent**
    - On entering `ASCENT_FAST`:
      - Increase ascent speed.
      - Disable horizontal input (optional or keep; collisions are disabled anyway).
    - In update:
      - Same as `ASCENT` but no collision checks.
      - When `hookY <= surfaceY`:
        - Clamp to surface.
        - Switch to `SURFACE_SUMMARY`.

15. **Counters switching**
    - During descent:
      - Immediately switch from coin to fish counter.
    - During ascent:
      - Fish counter visible.
    - Just before reaching surface:
      - Switch back to coin counter (e.g., when hookY < small threshold above surface).
      - Hide fish counter.

16. **Surface summary & economy**
    - On entering `SURFACE_SUMMARY`:
      - Freeze hook at surface.
      - For each caught fish:
        - Play a “jump” animation sequentially or in parallel:
          - Move fish up and down, show value and rarity tag.
          - Trigger coin burst effect (simple expanding circles or small coin icons).
      - Sum total value:
        - Animate a counter from 0 to total.
      - After animation:
        - Animate coins flying from total to coin counter (simple translation).
        - Add total to `coins`.
        - Update coin counter display.
    - After summary complete:
      - Increment `roundIndex`.
      - If `roundIndex <= 3`:
        - Reset hook/line to idle at surface.
        - Show depth gauge and upgrades.
        - Switch to `IDLE`.
      - Else:
        - Switch to `END_SCREEN`.

17. **Upgrades**
    - In `IDLE`:
      - Show two upgrade buttons with current tier and cost.
      - On click:
        - Check if enough `coins`.
        - If yes:
          - Deduct coins.
          - Increase `maxFish` or `maxDepth` to next tier.
          - Update button label and disable if at max tier.
          - Update depth gauge labels if `maxDepth` changed.
        - If not enough coins:
          - Brief shake or disabled feedback.

18. **End screen**
    - Show final coin total and short message.
    - Optionally show “Play again” (reset all state) or CTA.

19. **Animation loop**
    - Implement main `loop(timestamp)`:
      - Compute `dt`.
      - Update state machine (camera, hook, fish, gauge, etc.).
      - Render all entities (hook, line, fish, boat, UI).
      - `requestAnimationFrame(loop)`.

---

### 12. Simplifications & Clarifications vs PRD

- **Min depth definition**:
  - PRD: “min depth will be the max depth-2m”.
  - Instruction: “minimum depth is defined as (maxDepth - 3m) and must be visually labeled as ‘MIN’”.
  - Implementation: use `maxDepth - 3m` and label “MIN”. This is a deliberate deviation to follow the latest instruction.
- **Camera behavior**:
  - Simplified to vertical follow only (no horizontal parallax).
- **3D representation**:
  - Pseudo-3D via CSS transforms and scaling; no real 3D models or complex perspective math.
- **Fish behavior**:
  - No complex AI; simple horizontal swim with bobbing.
- **Effects**:
  - Coin bursts, rarity labels, and coin fly animations are simple DOM animations (scale/translate/opacity), not particle systems.
- **Input**:
  - Horizontal hook control is via pointer drag (mouse/touch) only during ascent; no keyboard controls.
- **Round length**:
  - Not time-limited beyond ascent/descent; no additional timers.

This plan ensures accurate hook–fish collision based on real positional overlap, correct line origin at the rod tip, a well-defined depth gauge pendulum, and a clear spatial hierarchy among boat, character, rod, line, and hook, all within a single self-contained HTML file using DOM + CSS 3D transforms.
