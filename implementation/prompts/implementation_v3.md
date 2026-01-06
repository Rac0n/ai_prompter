# Implementation Prompt v1 — Baseline

Implement this game for me as described below.

## Technical Plan – “Fishing In The Deep” Single-File HTML5 Playable

---

### 1. Overall Architecture & Core Systems

**Single-file structure**

- One `index.html` file containing:
  - Inline `<style>` for all CSS.
  - Inline `<script>` for all JS.
  - All assets are CSS shapes / gradients / simple SVG paths (no external images).

**Main subsystems**

- **State machine / Game flow**
  - Global `gameState` enum:
    - `LOADING` (optional, very short)
    - `LOBBY` (upgrades + play gauge)
    - `CASTING` (gauge running, waiting for tap)
    - `DESCENDING` (hook going down, camera follows)
    - `BOTTOM_PAUSE` (short pause; longer on first round with tutorial)
    - `ASCENDING` (hook going up, player controls horizontal)
    - `SURFACE_SUMMARY` (fish payout animation + coin tally)
    - `END_SCREEN` (after 3 rounds)
- **World simulation**
  - Manages hook position, fish positions, camera offset, collisions.
- **Rendering**
  - DOM-based: each entity is a `<div>` with CSS transforms.
  - A render loop (`requestAnimationFrame`) applies transforms based on world state.
- **Input**
  - Pointer/touch events for:
    - Gauge “stop” tap.
    - Horizontal dragging of hook during ascent.
- **Economy & progression**
  - Coins, max fish capacity, max depth upgrades, round counter.

---

### 2. Layout Strategy – Full Viewport Occupation

**Viewport usage**

- Root container:
  - `#app`:
    - `position: fixed; inset: 0; width: 100vw; height: 100vh; overflow: hidden;`
    - Background gradient (sky + sea).
- Two main layers:
  - `#ui-layer` – HUD, buttons, counters, gauge, tutorial text.
    - `position: absolute; inset: 0; pointer-events: none;`
    - Individual UI elements re-enable pointer-events as needed.
  - `#world-layer` – 3D-ish scene (boat, water surface, hook, fish).
    - `position: absolute; inset: 0; overflow: hidden;`
    - `transform-style: preserve-3d;`
    - `perspective` applied on parent container.

**Responsive scaling**

- Use **relative units**:
  - Define a “world width” in CSS units tied to viewport width:
    - Example: `worldWidth = 100` logical units mapped to `100vw`.
  - Height is effectively unbounded in world coordinates (depth), but visually:
    - Vertical mapping uses `vh` for visible region.
- UI scales with viewport:
  - Use `clamp()` for font sizes and element sizes (e.g. `clamp(12px, 2.5vw, 24px)`).
- No letterboxing: content always fills viewport; world camera moves vertically to follow hook instead of shrinking.

---

### 3. Coordinate System Mapping (World → DOM)

**World coordinates**

- 2D world with pseudo-depth:
  - `x`: horizontal position, range `[-worldHalfWidth, +worldHalfWidth]`.
  - `y`: depth (downwards positive), `0` at surface, increasing as we go deeper.
  - `z`: pseudo-depth for parallax (optional; or derive from `y`).
- Example:
  - `worldWidth = 10` units → `x ∈ [-5, 5]`.
  - `maxDepth` from upgrades: e.g. 5, 10, 15, 20, 30 (meters).
  - Use `y` in meters directly.

**Screen mapping**

- Horizontal:
  - `screenX = (x / worldWidth) * viewportWidth + viewportWidth / 2`.
- Vertical (camera-following):
  - Maintain `cameraY` (world depth at vertical center of screen).
  - `screenY = (y - cameraY) * verticalScale + viewportHeight / 2`.
  - `verticalScale` chosen so that:
    - At any time, a certain vertical range around the hook is visible.
    - Example: visible world height ~ `maxDepth / 2` mapped to `100vh`.
- Implementation simplification:
  - Precompute `pxPerWorldX = window.innerWidth / worldWidth`.
  - `pxPerWorldY` can be dynamic based on current `maxDepth` or fixed for simplicity.

**DOM transform usage**

- Each entity `<div>` gets:
  - `transform: translate3d(screenXpx, screenYpx, translateZpx) scale(scaleFactor);`
- All screen-space mapping done in JS; CSS only defines base size and anchor (e.g. center or bottom-center).

---

### 4. Pseudo-3D Approach

**Depth → scale & translateZ**

- Use CSS 3D transforms to fake depth:
  - For each fish / hook / boat:
    - Compute a `depthFactor` from `y` or explicit `z`.
    - Example:
      - `normalizedDepth = clamp(y / maxDepth, 0, 1)`.
      - `scale = 1 + normalizedDepth * 0.5` (deeper objects slightly larger / closer).
      - `translateZ = normalizedDepth * 300px` (towards camera).
- Visual layering:
  - Boat and surface near `translateZ: 0`.
  - Hook slightly closer (e.g. `translateZ: 100px`).
  - Fish vary: some “behind” hook, some “in front”:
    - Use `zIndex` + `translateZ` for ordering.
- Perspective:
  - Apply `perspective: 800px` (tunable) on `#world-layer` parent.
  - Optionally tilt the entire world slightly:
    - `#world-layer { transform: rotateX(15deg); }`
    - Gives a “looking into the water” feel.

**3D shapes via CSS**

- Fisherman/boat:
  - Simple rectangles with gradients and slight 3D transforms.
- Hook:
  - Vertical line + small curved “hook” built with borders or pseudo-elements.
- Fish:
  - Rounded rectangles / ovals with gradient, tail triangle, simple eye.
  - Slight `rotateY` or `rotateZ` for variety.

---

### 5. Hook Movement & Input Handling

**Hook states**

- Properties:
  - `hook = { x, y, vx, vy, width, height, caughtFishIds: [] }`.
- Vertical motion:
  - During `DESCENDING`:
    - `vy = descentSpeed` (positive).
    - `y += vy * dt`.
    - Stop at `targetDepth` (from gauge).
  - During `ASCENDING`:
    - `vy = -ascentSpeed` (negative).
    - If `caughtFish.length >= maxFishCapacity`, increase `ascentSpeed` (fast return).
    - `y += vy * dt` until `y <= 0` (surface).
- Horizontal motion (player control only during ASCENDING):
  - Input model:
    - On pointer down/move:
      - Map pointer X to world X:
        - `x = ((pointerX / viewportWidth) - 0.5) * worldWidth`.
      - Optionally smooth with lerp:
        - `hook.x += (targetX - hook.x) * 0.2`.
    - On pointer up:
      - Keep last position; no auto-centering.
  - Clamp:
    - `hook.x` clamped to `[-worldHalfWidth + margin, +worldHalfWidth - margin]`.

**Input events**

- Use `pointerdown`, `pointermove`, `pointerup` on `#world-layer`:
  - Only active in `ASCENDING`.
  - Prevent default to avoid scrolling.
- Gauge tap:
  - `pointerdown` on Play button area in `LOBBY` / `CASTING` to stop gauge.

---

### 6. Fish Spawning & Movement

**Fish data model**

- Each fish:
  - `id`
  - `x, y`
  - `width, height` (for collision)
  - `value` (coins)
  - `rarity` (common/rare/legendary)
  - `caught` (bool)
  - `attachedToHook` (bool)
  - `horizontalSpeed` (for swimming)
  - `direction` (`1` or `-1`)
  - `depthBand` (for controlling spawn depth and rarity).

**Spawn logic**

- At start of each round (before descent):
  - Generate a pool of fish within `[0, maxDepth]`.
  - Depth bands:
    - Shallow (0–⅓ maxDepth): mostly common.
    - Mid (⅓–⅔): mix of common/rare.
    - Deep (⅔–max): more rare/legendary.
  - For each band:
    - Random number of fish (e.g. 6–12 total).
    - Random `x` in `[-worldHalfWidth+margin, +worldHalfWidth-margin]`.
    - Random `y` within band.
    - Assign `value` and `rarity` based on band.
- Movement:
  - Simple horizontal oscillation:
    - `x += direction * horizontalSpeed * dt`.
    - If `x` hits bounds, flip `direction`.
  - Optional small vertical bobbing (sinusoidal) for visual life; keep collision box centered.

**Fish lifecycle**

- `alive` fish rendered and collidable.
- When caught:
  - `caught = true; attachedToHook = true;`
  - Position becomes relative to hook (stacked vertically along hook line).
- After surface summary:
  - All caught fish removed from world; new fish spawn next round.

---

### 7. Collision Detection – Hook vs Fish

**Core requirement**

- Collision must depend on **horizontal alignment** and **vertical proximity**.
- No “auto catch” based purely on depth/time.

**Collision volume definitions**

- Hook collision box:
  - Centered at `hook.x, hook.y`.
  - Width: narrow, e.g. `hookWidth = 0.5` world units.
  - Height: vertical segment around hook tip, e.g. `hookHeight = 0.8` world units.
- Fish collision box:
  - Centered at `fish.x, fish.y`.
  - Width/height based on visual size (e.g. 1.0 x 0.5 world units).

**Detection algorithm**

- Only during `ASCENDING` and while `caughtFish.length < maxFishCapacity`.
- For each fish where `!fish.caught`:
  - Compute AABB overlap:
    - `dx = Math.abs(fish.x - hook.x);`
    - `dy = Math.abs(fish.y - hook.y);`
    - `overlapX = dx < (hookWidth/2 + fish.width/2);`
    - `overlapY = dy < (hookHeight/2 + fish.height/2);`
  - If `overlapX && overlapY` → collision.
- This ensures:
  - Player must align hook horizontally with fish.
  - Simply being at same depth (vertical) is not enough.

**Post-collision handling**

- On collision:
  - Attach fish to hook:
    - `fish.attachedToHook = true;`
    - Store offset index: `fish.slotIndex = hook.caughtFishIds.length`.
    - Add `fish.id` to `hook.caughtFishIds`.
  - Play catch effect:
    - Scale bounce on fish element.
    - Floating text: `+value` and optional `RARE!`, `AMAZING!`, `LEGENDARY!`.
  - Update fish counter (UI).
- When capacity reached:
  - Immediately increase `ascentSpeed` to “fast return”.
  - Disable further collision checks (or early exit).

---

### 8. Gameplay Flow Aligned with PRD

**Initial setup**

- Start with:
  - `coins = 100`.
  - `maxFishCapacity = 6`.
  - `maxDepth = 5` (meters).
  - `round = 1`.
- UI:
  - Coin counter visible.
  - Upgrade buttons visible.
  - Play button with gauge visible.
  - Fish counter hidden.

**Upgrades (in LOBBY)**

- Two upgrade buttons:
  - Max Fish:
    - Levels: 6 (base), 7 (50), 8 (100), 9 (200), 10 (400 coins).
  - Max Depth:
    - Levels: 5m (base), 10m (50), 15m (75), 20m (150), 30m (300 coins).
- On click:
  - Check coins ≥ cost and not at max level.
  - Deduct coins, update level, update label.
  - Update internal `maxFishCapacity` / `maxDepth`.
- Buttons disabled if insufficient coins or maxed.

**Casting (gauge)**

- When Play pressed:
  - Transition to `CASTING`.
  - Gauge pointer oscillates:
    - Value `t` from 0→1→0 in a ping-pong loop.
    - Use `easeInOut` at ends.
  - Depth mapping:
    - `minDepth = maxDepth - 2` (clamped to ≥ 1m).
    - `targetDepth = minDepth + t * (maxDepth - minDepth)`.
- On second tap (or same Play button):
  - Stop gauge.
  - Fix `targetDepth`.
  - Transition to `DESCENDING`.
  - Hide coin counter, show fish counter (0 and empty bar).

**Descending**

- Spawn fish for this round.
- Hook starts at `y = 0`, `x = 0`.
- Camera follows:
  - `cameraY` lerps towards `hook.y` so hook stays near center.
- When `hook.y >= targetDepth`:
  - `hook.y = targetDepth`.
  - Transition to `BOTTOM_PAUSE`.

**Bottom pause**

- Pause duration:
  - If `round === 1`: ~2s.
    - Show tutorial text: “Move the hook to catch fish”.
  - Else: ~0.5–1s.
- Hook stationary; no input.
- After pause:
  - Transition to `ASCENDING`.

**Ascending & catching**

- Hook moves upward at base speed.
- Player can drag horizontally to align with fish.
- Each collision:
  - Attach fish to hook.
  - Increment fish counter and fill bar:
    - `fill = caughtCount / maxFishCapacity`.
- When `caughtCount === maxFishCapacity`:
  - Increase ascent speed (fast).
  - Disable further catches.
- When hook reaches surface (`y <= 0`):
  - Transition to `SURFACE_SUMMARY`.
  - Just before: swap fish counter → coin counter.

**Surface summary**

- Hook and attached fish visible near surface.
- For each caught fish (sequential or slight overlap):
  - Play “jump” animation (fish bounces).
  - Show coin amount text and rarity label if applicable.
  - Coin burst effect from fish → coin counter.
  - Add fish value to a temporary “round total”.
- After all fish processed:
  - Show summary panel:
    - “Total catch: X coins”.
    - Slight counting animation from 0→X.
  - Animate coins flying from summary to main coin counter.
  - Add X to `coins`.
- End of summary:
  - Increment `round`.
  - If `round <= 3`:
    - Reset to `LOBBY`:
      - Clear fish, reset hook, show upgrades + gauge.
  - Else:
    - Transition to `END_SCREEN`:
      - Show final coins, CTA, etc.

---

### 9. Entities & Data Models

**Global game state**

```text
GameState {
  currentState: enum,
  round: number (1–3),
  coins: number,
  maxFishCapacity: number,
  maxDepth: number,
  upgrades: {
    fishLevelIndex: number,
    depthLevelIndex: number
  },
  uiFlags: {
    showTutorial: boolean,
    ...
  }
}
```

**Hook**

```text
Hook {
  x: number,
  y: number,
  vx: number,
  vy: number,
  width: number,
  height: number,
  caughtFishIds: number[],
  maxCapacity: number,
  fastReturn: boolean
}
```

**Fish**

```text
Fish {
  id: number,
  x: number,
  y: number,
  width: number,
  height: number,
  value: number,
  rarity: 'common' | 'rare' | 'legendary',
  depthBand: 'shallow' | 'mid' | 'deep',
  direction: -1 | 1,
  horizontalSpeed: number,
  caught: boolean,
  attachedToHook: boolean,
  slotIndex: number | null
}
```

**Gauge**

```text
Gauge {
  t: number,          // 0–1
  direction: 1 | -1,  // ping-pong
  speed: number,      // normalized per second
  active: boolean
}
```

**Camera**

```text
Camera {
  y: number,          // center depth
  targetY: number,
  lerpFactor: number  // 0–1 per frame
}
```

---

### 10. Step-by-Step Implementation Plan (Optimized for AI Code Generation)

1. **HTML skeleton**
   - Create `#app` container with:
     - `#world-layer`
     - `#ui-layer`
   - Within `#ui-layer`:
     - Coin counter.
     - Fish counter (bar + number, initially hidden).
     - Upgrade panel (two buttons with labels and costs).
     - Play button with gauge (pointer element).
     - Tutorial text placeholder.
     - Summary panel placeholder.
     - End screen placeholder.

2. **Base CSS**
   - Set `html, body` to `margin:0; padding:0; width:100%; height:100%; overflow:hidden;`.
   - Style `#app` as full-screen fixed.
   - Apply background gradient (sky + water).
   - Define `#world-layer` with `position:absolute; inset:0; transform-style:preserve-3d;`.
   - Apply `perspective` on parent of `#world-layer`.
   - Define base styles for:
     - Boat, hook, fish shapes.
     - UI elements (buttons, counters, bars).
   - Use `clamp()` for font sizes and responsive widths.

3. **JS: Initialization**
   - On DOMContentLoaded:
     - Cache DOM references.
     - Initialize game state, hook, camera, gauge.
     - Set event listeners for:
       - Resize (recompute viewport sizes, scaling factors).
       - Pointer events on world layer (for hook control).
       - Pointer events on Play button (gauge).
       - Pointer events on upgrade buttons.
     - Start main loop with `requestAnimationFrame`.

4. **JS: Coordinate mapping utilities**
   - Implement functions:
     - `worldToScreenX(x)` and `worldToScreenY(y)`.
     - `updateViewportMetrics()` to set `pxPerWorldX`, `pxPerWorldY`.
     - `setEntityTransform(domElement, x, y, depthFactor)`.

5. **JS: State machine**
   - Implement `setState(newState)`:
     - Handle entering logic:
       - `LOBBY`: show upgrades, play button, coin counter; hide fish counter, summary.
       - `CASTING`: start gauge; hide upgrades.
       - `DESCENDING`: spawn fish, reset hook, set camera target.
       - `BOTTOM_PAUSE`: start pause timer, show tutorial if first round.
       - `ASCENDING`: enable hook control.
       - `SURFACE_SUMMARY`: disable input, start summary sequence.
       - `END_SCREEN`: show final UI.
   - In main loop, switch on `gameState.currentState` to update behavior.

6. **JS: Gauge system**
   - In `CASTING`:
     - Update `gauge.t` each frame:
       - `t += direction * speed * dt;`
       - If `t > 1` or `t < 0`, clamp and flip direction.
     - Update gauge pointer DOM position.
   - On Play button tap during `CASTING`:
     - Compute `targetDepth` from `gauge.t`.
     - Transition to `DESCENDING`.

7. **JS: Fish spawning**
   - Implement `spawnFishForRound()`:
     - Clear existing fish array.
     - For each depth band, create fish with random positions and properties.
     - Create corresponding DOM elements and attach to `#world-layer`.
   - Store mapping `fish.id → domElement`.

8. **JS: Hook & camera update**
   - In main loop:
     - Update hook position based on state (descending/ascending).
     - Update camera:
       - `camera.targetY = hook.y;`
       - `camera.y += (camera.targetY - camera.y) * camera.lerpFactor;`
   - Apply transforms to hook DOM element using world→screen mapping.

9. **JS: Input handling for hook**
   - On `pointerdown` in `ASCENDING`:
     - Set `isDragging = true`.
     - Update `targetHookX` from pointerX.
   - On `pointermove` while `isDragging`:
     - Update `targetHookX`.
   - On `pointerup`:
     - `isDragging = false`.
   - Each frame in `ASCENDING`:
     - `hook.x += (targetHookX - hook.x) * 0.3;` (or directly set for snappy control).
     - Clamp to bounds.

10. **JS: Fish movement & collision**
    - Each frame:
      - For each fish not caught:
        - Update `x` with horizontal swim; flip at bounds.
        - Optionally bob `y` slightly (without affecting collision center).
      - If `ASCENDING` and `hook.caughtFishIds.length < maxCapacity`:
        - Run collision detection:
          - Compute AABB overlap between hook and fish.
          - On collision:
            - Mark fish as caught/attached.
            - Assign `slotIndex`.
            - Push fish.id to `hook.caughtFishIds`.
            - Trigger catch animation (CSS class toggle).
            - Update fish counter UI.
        - If capacity reached:
          - Set `hook.fastReturn = true;` and increase ascent speed.

11. **JS: Rendering loop**
    - For each frame:
      - Update game logic by state.
      - For hook:
        - Compute `screenX`, `screenY`, `depthFactor`.
        - Apply transform.
      - For each fish:
        - If not attached:
          - Use world `x, y` for transform.
        - If attached:
          - Position relative to hook:
            - `fish.y = hook.y - (slotIndex * spacing);`
            - `fish.x = hook.x;`
        - Apply transform with depthFactor.
      - Update UI elements (counters, bars, gauge pointer).

12. **JS: Surface summary sequence**
    - On entering `SURFACE_SUMMARY`:
      - Freeze hook at surface position.
      - Disable input.
      - Start a coroutine-like sequence (timed steps):
        - For each caught fish:
          - Trigger jump animation (add CSS class).
          - Show floating text with `+value` and rarity.
          - Add to `roundTotal`.
          - Delay small amount between fish (e.g. 200–300ms).
        - After all fish:
          - Show summary panel with `roundTotal`.
          - Animate count up.
          - Animate coins flying to coin counter (CSS keyframes).
          - Add `roundTotal` to `coins`.
      - After animations:
        - Clear fish from DOM and array.
        - Reset hook.
        - Increment `round`.
        - If `round <= 3`, `setState(LOBBY)`, else `setState(END_SCREEN)`.

13. **JS: End screen**
    - Show final coins and simple CTA text.
    - Optionally allow “Replay” to reset all state.

14. **Polish & performance**
    - Debounce resize events.
    - Use `will-change: transform` on moving elements.
    - Limit number of fish to keep DOM light (e.g. 10–15 max).
    - Use CSS transitions/animations for:
      - Gauge pointer easing.
      - Catch bounce.
      - Coin bursts.
      - Summary panel entrance.

---

### 11. Simplifications vs PRD (Explicit)

- **Visual assets**
  - All visuals are simple CSS shapes and gradients; no custom art.
- **3D**
  - Pseudo-3D only via CSS transforms (scale, translateZ, rotateX); no actual 3D models.
- **Camera**
  - Single vertical-follow camera; no complex camera paths or zoom.
- **Fish behavior**
  - Simple horizontal swim and optional bobbing; no complex AI or schooling.
- **Rarity logic**
  - Depth-based probability only; no sophisticated loot tables.
- **Effects**
  - Coin bursts and “titles” (RARE!, AMAZING!, LEGENDARY!) are simple text + scale/opacity animations; no particle systems.
- **Economy**
  - No persistence across sessions; all progress resets on reload.
- **Gauge**
  - Single-tap to start, second tap to stop; no drag-based gauge interaction.
- **Tutorial**
  - Single text line during first bottom pause, no multi-step tutorial.

This plan is structured so an AI can translate each step into concrete HTML/CSS/JS within a single self-contained file while respecting the full-viewport and collision-based hooking requirements.
