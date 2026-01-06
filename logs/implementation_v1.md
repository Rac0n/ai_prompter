# AI Generation Log

**Model:** GPT-5.1  
**Timestamp:** 2026-01-06 12:05:33 UTC  
**Prompt File:** implementation/prompts/implementation_v1.md

---

## Prompt
```markdown
# Implementation Prompt v1 — Baseline

Implement this game for me as described below.

# Technical Implementation Plan — “Fishing In The Deep” (Single HTML Playable)

This plan assumes a **single self-contained HTML file** with inline CSS and JS (no external build tools), suitable for a playable ad. Visuals are simple 3D-like representations using CSS transforms / gradients / perspective, not real 3D engines.

---

## 1. Core Systems & Architecture

### 1.1 Overall Structure

- **Single HTML file**:
  - `<style>`: layout, 3D-ish visuals, animations.
  - `<script>`: game logic, state machine, rendering.
  - Minimal DOM structure with a few main containers:
    - HUD (coins, fish counter, upgrade buttons, play button).
    - Gauge (power bar with pendulum pointer).
    - “Water” scene (fisherman at top, vertical column where hook and fish live).
    - Overlay/tutorial/end screens.

- **No external dependencies**:
  - Use vanilla JS (`requestAnimationFrame`, `setTimeout`, `addEventListener`).
  - Use CSS transitions/animations where easy; JS for gameplay-critical motion.

### 1.2 Game State Machine

Use a simple finite state machine to control flow:

```js
const GameState = {
  PRE_ROUND: 'PRE_ROUND',        // Upgrades + gauge visible
  GAUGE_AIM: 'GAUGE_AIM',        // Pointer moving, waiting for click
  DESCENDING: 'DESCENDING',      // Hook going down, camera following
  AT_DEPTH_PAUSE: 'AT_DEPTH_PAUSE', // Pause at depth (tutorial on first round)
  ASCENDING: 'ASCENDING',        // Hook going up, player can move horizontally
  SURFACE_SUMMARY: 'SURFACE_SUMMARY', // Fish value animations, coin burst
  ROUND_END: 'ROUND_END',        // Transition to next round or final end screen
  GAME_OVER: 'GAME_OVER'         // End screen after 3 rounds
};
```

A central `update()` loop (via `requestAnimationFrame`) will:

- Advance animations (hook position, camera offset, pointer).
- Check collisions (hook vs fish).
- Trigger transitions between states.

### 1.3 Coordinate System & Camera

- **World coordinates**:
  - `y = 0` at water surface.
  - Positive `y` going **down** (depth in meters).
  - `x` horizontal position (arbitrary units, mapped to screen width).

- **Depth scaling**:
  - 1 meter → fixed pixel value (e.g., `1m = 40px`) to map depth to vertical position.

- **Camera**:
  - Camera’s vertical offset `cameraY` follows the hook:
    - `cameraY = hook.y - VIEWPORT_CENTER_Y` (clamped so surface can be at top).
  - Scene container uses CSS `transform: translateY(-cameraYInPixels)` to simulate scrolling.

### 1.4 Rendering Approach

- Use **DOM elements** for:
  - Hook.
  - Fish.
  - Fisherman/boat.
  - HUD.

- “3D” look:
  - CSS `transform: perspective(...) rotateX(...)` on the water container.
  - Simple shapes:
    - Fisherman: stacked divs (body, head).
    - Fish: oval div with tail triangle (CSS `::before`/`::after`).
    - Hook: vertical line with small curve (pseudo-element).

- Animations:
  - Position via JS: set `style.transform = translate3d(x, y, 0)`.
  - Bouncy effects via CSS keyframes or JS tweening.

---

## 2. Gameplay Flow

### 2.1 High-Level Round Flow

For each of the 3 rounds:

1. **PRE_ROUND**
   - Show coin counter (100 initial, then updated).
   - Show upgrade buttons (max fish, max depth) with current costs.
   - Show Play button with gauge.
   - On Play click → start gauge pointer motion → `GAUGE_AIM`.

2. **GAUGE_AIM**
   - Pointer moves left-right in pendulum motion (min-max-min).
   - On click:
     - Freeze pointer.
     - Compute target depth from pointer position.
     - Hide coin counter, show fish counter (reset to 0; bar empty).
     - Initialize fish for this round (spawn positions).
     - Start hook descent → `DESCENDING`.

3. **DESCENDING**
   - Hook moves from surface (y=0) down to `targetDepth`.
   - Camera follows.
   - On reaching depth:
     - Pause 0.5–1s.
     - If first round: show tutorial text (“move the hook to catch fish”) for ~2s.
     - Then start ascending → `AT_DEPTH_PAUSE` then `ASCENDING`.

4. **ASCENDING**
   - Hook moves upward from `targetDepth` to surface.
   - Player can drag (or pointer/touch move) horizontally to steer hook.
   - When hook overlaps fish:
     - If not at max fish capacity:
       - Mark fish as caught, attach to hook, update fish counter & bar.
       - Show value pop-up and possible rarity label.
     - If capacity reached:
       - Immediately increase hook vertical speed to “fast ascent”.
       - Disable further catches.
   - Near surface:
     - Swap fish counter back to coin counter (just before hook appears at top).

5. **SURFACE_SUMMARY**
   - Hook reaches surface.
   - Animate caught fish jumping / bouncing near fisherman.
   - For each fish:
     - Show its coin value and rarity label.
     - Play coin burst effect (small coin elements flying to coin counter).
   - After all fish processed:
     - Show total coins earned this round.
     - Animate coins flying from total to coin counter.
     - Update coin counter value with a counting animation.
   - Then → `ROUND_END`.

6. **ROUND_END**
   - If roundsPlayed < 3:
     - Reset hook & camera to initial positions.
     - Clear fish DOM.
     - Show Play button, upgrades again → `PRE_ROUND`.
   - Else:
     - Show final summary screen → `GAME_OVER`.

7. **GAME_OVER**
   - Show total coins, maybe “Thanks for playing” / CTA placeholder.
   - No further interaction needed for this assignment.

---

## 3. Entities & Data

### 3.1 Global Game State

```js
const game = {
  state: GameState.PRE_ROUND,
  round: 1,
  maxRounds: 3,

  coins: 100,

  // Upgrades
  maxFish: 6,
  maxDepth: 5, // meters

  // Upgrade levels & costs
  maxFishUpgradeIndex: 0,
  maxFishUpgradeSteps: [
    { value: 7, cost: 50 },
    { value: 8, cost: 100 },
    { value: 9, cost: 200 },
    { value: 10, cost: 400 }
  ],
  maxDepthUpgradeIndex: 0,
  maxDepthUpgradeSteps: [
    { value: 10, cost: 50 },
    { value: 15, cost: 75 },
    { value: 20, cost: 150 },
    { value: 30, cost: 300 }
  ],

  // Gauge
  gauge: {
    t: 0,                 // time parameter for pendulum
    direction: 1,         // 1 or -1
    position: 0.5,        // 0..1 across gauge
    isActive: false
  },

  // Hook
  hook: {
    x: 0,                 // world x
    y: 0,                 // world y (depth)
    targetDepth: 0,
    speedDown: 6,         // m/s equivalent (tuned)
    speedUp: 4,
    speedUpFast: 10,
    caughtFish: [],       // references to fish entities
    maxFishThisRound: 6   // alias from game.maxFish
  },

  // Camera
  cameraY: 0,

  // Fish
  fishList: [],           // array of fish entities

  // UI
  fishCaughtCount: 0,
  fishCaughtMax: 6,
  totalCoinsEarned: 0
};
```

### 3.2 Fish Entity

```js
function createFish(id, x, y, depthTier) {
  const valueByTier = { shallow: 5, mid: 10, deep: 20, abyss: 40 };
  const rarityLabelsByTier = {
    shallow: null,
    mid: 'Nice!',
    deep: 'Rare!',
    abyss: 'Legendary!'
  };

  return {
    id,
    x, y,                 // world coordinates
    width: 1.0,           // collision radius-ish (in meters)
    height: 0.5,
    value: valueByTier[depthTier],
    rarityLabel: rarityLabelsByTier[depthTier],
    depthTier,
    isCaught: false,
    dom: null             // reference to DOM element
  };
}
```

Depth tiers:
- `0–5m`: shallow.
- `5–15m`: mid.
- `15–25m`: deep.
- `25m+`: abyss.

### 3.3 UI Elements (DOM References)

On init, cache:

```js
const dom = {
  coinCounter: document.getElementById('coin-counter'),
  fishCounter: document.getElementById('fish-counter'),
  fishBarFill: document.getElementById('fish-bar-fill'),
  playButton: document.getElementById('play-button'),
  gaugePointer: document.getElementById('gauge-pointer'),
  gaugeTrack: document.getElementById('gauge-track'),
  maxFishBtn: document.getElementById('upgrade-max-fish'),
  maxDepthBtn: document.getElementById('upgrade-max-depth'),
  scene: document.getElementById('scene'),
  hook: document.getElementById('hook'),
  fisherman: document.getElementById('fisherman'),
  tutorialOverlay: document.getElementById('tutorial'),
  summaryPanel: document.getElementById('summary'),
  endScreen: document.getElementById('end-screen')
};
```

---

## 4. Step-by-Step Implementation Plan

### 4.1 HTML Skeleton

1. **Base structure**:

```html
<body>
  <div id="game-root">
    <div id="hud">
      <div id="coin-counter">100</div>
      <div id="fish-counter" class="hidden">
        <span id="fish-count-text">0</span>
        <div id="fish-bar">
          <div id="fish-bar-fill"></div>
        </div>
      </div>

      <div id="upgrades">
        <button id="upgrade-max-fish">Max Fish: 6 (Next: 7 for 50)</button>
        <button id="upgrade-max-depth">Max Depth: 5m (Next: 10m for 50)</button>
      </div>

      <div id="play-area">
        <button id="play-button">
          <div id="gauge">
            <div id="gauge-track">
              <div id="gauge-pointer"></div>
            </div>
          </div>
          <span>Play</span>
        </button>
      </div>
    </div>

    <div id="water-container">
      <div id="scene">
        <div id="fisherman"></div>
        <div id="hook"></div>
        <!-- fish elements appended dynamically -->
      </div>
    </div>

    <div id="tutorial" class="overlay hidden">Move the hook to catch fish</div>

    <div id="summary" class="overlay hidden">
      <div id="summary-content"></div>
    </div>

    <div id="end-screen" class="overlay hidden">
      <div id="end-content"></div>
    </div>
  </div>
</body>
```

2. Ensure all IDs match those referenced in JS.

### 4.2 CSS Layout & Visuals

1. **General layout**:
   - `#game-root`: fixed aspect ratio (e.g., 9:16), centered.
   - `#hud`: positioned at top overlaying water.
   - `#water-container`: fills most of vertical space below HUD.

2. **Water & 3D-ish effect**:
   - `#water-container`:
     - Background gradient (light blue top → dark blue bottom).
     - `overflow: hidden`.
   - `#scene`:
     - `position: relative;`
     - `transform-style: preserve-3d;`
     - Optional `transform: perspective(600px) rotateX(10deg);` for subtle 3D.

3. **Fisherman**:
   - Positioned at top center of `#scene`.
   - Simple box shapes with slight shadow.

4. **Hook**:
   - `#hook`:
     - `position: absolute;`
     - narrow vertical rectangle.
     - small curved bottom via `::after`.

5. **Fish**:
   - `.fish`:
     - `position: absolute;`
     - width/height in px mapped from meters.
     - border-radius: 50% for body.
     - tail via `::after` triangle.
     - color by depth tier.

6. **Gauge**:
   - `#gauge-track`:
     - horizontal bar.
   - `#gauge-pointer`:
     - small vertical line or circle.
     - `transform: translateX(...)` controlled by JS.

7. **Counters & bars**:
   - `#coin-counter`, `#fish-counter`:
     - styled as pill boxes.
   - `#fish-bar`:
     - background track.
   - `#fish-bar-fill`:
     - width set as percentage of `fishCaughtCount / fishCaughtMax`.

8. **Overlays**:
   - `.overlay`:
     - full-screen semi-transparent background.
     - centered text.

9. **Animations**:
   - Define keyframes for:
     - `@keyframes bounce` for fish value pop-ups.
     - `@keyframes coin-burst` for small coins.
   - Use `animation` on temporary elements created via JS.

### 4.3 JS Initialization

1. On `window.onload`:
   - Cache DOM references.
   - Initialize `game` state.
   - Attach event listeners:
     - `playButton.onclick = onPlayClicked`.
     - `maxFishBtn.onclick = onUpgradeMaxFish`.
     - `maxDepthBtn.onclick = onUpgradeMaxDepth`.
     - Pointer/touch events on `water-container` or entire game for horizontal control during `ASCENDING`.

2. Start main loop:

```js
let lastTimestamp = 0;
function gameLoop(timestamp) {
  const dt = (timestamp - lastTimestamp) / 1000; // seconds
  lastTimestamp = timestamp;

  update(dt);
  requestAnimationFrame(gameLoop);
}
requestAnimationFrame(gameLoop);
```

### 4.4 Gauge Logic

1. **Start gauge** in `onPlayClicked` when in `PRE_ROUND`:
   - Set `game.state = GameState.GAUGE_AIM`.
   - `game.gauge.isActive = true;`
   - Reset `game.gauge.t = 0;`

2. **Update gauge** in `update(dt)` when `state === GAUGE_AIM`:
   - Use a simple ping-pong motion:
     ```js
     const speed = 1.2; // cycles per second
     game.gauge.t += dt * speed;
     const phase = game.gauge.t % 2; // 0..2
     let pos;
     if (phase < 1) pos = phase;      // 0..1
     else pos = 2 - phase;           // 1..0
     game.gauge.position = pos;      // 0..1
     ```
   - Convert `position` to pixel offset:
     ```js
     const trackWidth = dom.gaugeTrack.clientWidth;
     const pointerX = pos * trackWidth;
     dom.gaugePointer.style.transform = `translateX(${pointerX}px)`;
     ```

3. **Stop gauge and compute depth** on click during `GAUGE_AIM`:
   - Attach a one-time listener on `playButton` or entire game area:
     ```js
     function onGaugeStop() {
       if (game.state !== GameState.GAUGE_AIM) return;
       game.gauge.isActive = false;

       const minDepth = Math.max(0, game.maxDepth - 2);
       const maxDepth = game.maxDepth;
       const depth = minDepth + game.gauge.position * (maxDepth - minDepth);
       game.hook.targetDepth = depth;

       startDescent();
     }
     ```
   - Replace coin counter with fish counter:
     - `dom.coinCounter.classList.add('hidden');`
     - `dom.fishCounter.classList.remove('hidden');`
     - Reset fish counter values.

### 4.5 Hook Descent & Camera

1. **startDescent()**:
   - Set `game.state = GameState.DESCENDING;`
   - `game.hook.y = 0;`
   - `game.hook.x = 0;` (center).
   - Spawn fish for this round (see 4.6).
   - Update hook DOM position.

2. **Update in `DESCENDING`**:
   ```js
   game.hook.y += game.hook.speedDown * dt;
   if (game.hook.y >= game.hook.targetDepth) {
     game.hook.y = game.hook.targetDepth;
     enterDepthPause();
   }
   updateHookDom();
   updateCamera();
   ```

3. **Camera follow**:
   ```js
   function updateCamera() {
     const pxPerMeter = 40;
     const hookYpx = game.hook.y * pxPerMeter;
     const viewportCenter = 300; // px from top
     game.cameraY = Math.max(0, hookYpx - viewportCenter);
     dom.scene.style.transform = `translateY(${-game.cameraY}px)`;
   }
   ```

### 4.6 Fish Spawning

1. **On descent start**:
   - Clear `game.fishList` and remove previous fish DOM.
   - Decide number of fish (e.g., 20–30) based on `maxDepth`.
   - For each fish:
     - Random `y` between 1m and `game.maxDepth`.
     - Random `x` between -Xmax and Xmax (mapped to scene width).
     - Determine depth tier from `y`.
     - Create entity and DOM element:
       ```js
       const fish = createFish(id, x, y, tier);
       const el = document.createElement('div');
       el.className = 'fish ' + tier;
       fish.dom = el;
       dom.scene.appendChild(el);
       positionFishDom(fish);
       game.fishList.push(fish);
       ```
   - `positionFishDom(fish)` maps world `x,y` to px and sets `transform`.

### 4.7 Depth Pause & Tutorial

1. **enterDepthPause()**:
   - `game.state = GameState.AT_DEPTH_PAUSE;`
   - Determine pause duration:
     - `let pause = (game.round === 1) ? 2.0 : 0.7;`
   - If first round:
     - Show tutorial overlay.
   - Use `setTimeout` to start ascent:
     ```js
     setTimeout(() => {
       if (game.round === 1) dom.tutorialOverlay.classList.add('hidden');
       startAscent();
     }, pause * 1000);
     ```

### 4.8 Hook Ascent & Player Control

1. **startAscent()**:
   - `game.state = GameState.ASCENDING;`
   - `game.hook.caughtFish = [];`
   - `game.fishCaughtCount = 0;`
   - `game.fishCaughtMax = game.maxFish;`
   - `game.hook.maxFishThisRound = game.maxFish;`

2. **Player horizontal control**:
   - On `pointermove` / `touchmove`:
     - Only if `state === ASCENDING`.
     - Map pointer x within game root to world x:
       ```js
       const rect = dom.waterContainer.getBoundingClientRect();
       const relX = (event.clientX - rect.left) / rect.width; // 0..1
       const worldX = (relX - 0.5) * WORLD_WIDTH; // e.g., WORLD_WIDTH = 10m
       game.hook.x = clamp(worldX, -WORLD_WIDTH/2, WORLD_WIDTH/2);
       ```
   - Optionally smooth with interpolation for nicer feel.

3. **Update in `ASCENDING`**:
   ```js
   let speed = game.hook.speedUp;
   if (game.hook.caughtFish.length >= game.hook.maxFishThisRound) {
     speed = game.hook.speedUpFast;
   }
   game.hook.y -= speed * dt;
   if (game.hook.y <= 0) {
     game.hook.y = 0;
     onHookSurface();
   }
   updateHookDom();
   updateCamera();
   checkFishCollisions();
   handleCounterSwapNearSurface();
   ```

4. **Counter swap near surface**:
   - When `game.hook.y < 1m` and not yet swapped:
     - Hide fish counter, show coin counter.

### 4.9 Collision Detection & Catch Logic

1. **checkFishCollisions()**:
   - Only if `state === ASCENDING` and not at max capacity.
   - For each fish in `game.fishList`:
     - Skip if `fish.isCaught`.
     - Compute distance between hook and fish:
       ```js
       const dx = fish.x - game.hook.x;
       const dy = fish.y - game.hook.y;
       const dist = Math.sqrt(dx*dx + dy*dy);
       if (dist < CATCH_RADIUS) catchFish(fish);
       ```

2. **catchFish(fish)**:
   - Mark `fish.isCaught = true;`
   - Attach to hook:
     - Push into `game.hook.caughtFish`.
     - Optionally store offset so they appear stacked:
       ```js
       fish.offsetIndex = game.hook.caughtFish.length - 1;
       ```
   - Update fish counter:
     ```js
     game.fishCaughtCount = game.hook.caughtFish.length;
     dom.fishCountText.textContent = game.fishCaughtCount;
     const ratio = game.fishCaughtCount / game.fishCaughtMax;
     dom.fishBarFill.style.width = (ratio * 100) + '%';
     ```
   - Visual:
     - Move fish DOM to follow hook (in `updateHookDom`, position each caught fish relative to hook).
     - Play value pop-up:
       - Create temporary `<div class="fish-value-pop">+{value}</div>` near hook.
       - Add rarity label if `fish.rarityLabel`.
       - Apply `bounce` animation, then remove after animation end.

3. **Max capacity reached**:
   - When `game.hook.caughtFish.length === game.hook.maxFishThisRound`:
     - Subsequent collisions ignored.
     - Hook speed uses `speedUpFast`.

### 4.10 Surface Arrival & Summary

1. **onHookSurface()**:
   - `game.state = GameState.SURFACE_SUMMARY;`
   - Ensure counters: coin counter visible, fish counter hidden.
   - Stop player control (ignore pointer moves).
   - Start summary animation sequence.

2. **Summary sequence**:
   - Compute total value:
     ```js
     let roundTotal = 0;
     game.hook.caughtFish.forEach(f => roundTotal += f.value);
     game.totalCoinsEarned = roundTotal;
     ```
   - For each caught fish:
     - Move fish near fisherman (top of scene).
     - Animate jump/bounce (CSS animation).
     - Show value and rarity label again.
     - Spawn coin burst:
       - Create several small coin elements around fish.
       - Animate them moving upward and toward coin counter (CSS or JS).
       - Remove after animation.

   - After all fish processed:
     - Show summary overlay or panel:
       ```js
       dom.summaryPanel.classList.remove('hidden');
       dom.summaryContent.innerHTML = `You earned <span id="round-total">${roundTotal}</span> coins!`;
       ```
     - Animate coin counter increment:
       ```js
       const start = game.coins;
       const end = game.coins + roundTotal;
       animateCounter(start, end, 0.8, value => {
         dom.coinCounter.textContent = Math.floor(value);
       }, () => {
         game.coins = end;
         endSummary();
       });
       ```

3. **endSummary()**:
   - Hide summary overlay after short delay.
   - `game.round++`.
   - If `game.round > game.maxRounds`:
     - `enterGameOver();`
   - Else:
     - Reset state for next round:
       - Clear `game.hook.caughtFish`.
       - Remove caught fish DOM from scene.
       - Reset hook to surface.
       - Reset camera.
       - `game.state = GameState.PRE_ROUND;`
       - Show Play button and upgrades.

### 4.11 Upgrades

1. **Max Fish Upgrade** (`onUpgradeMaxFish`):
   - If `maxFishUpgradeIndex` >= steps length → disable button (set text “Maxed”).
   - Else:
     - Get next step: `step = maxFishUpgradeSteps[index];`
     - If `game.coins >= step.cost`:
       - Deduct coins.
       - `game.maxFish = step.value;`
       - `game.maxFishUpgradeIndex++;`
       - Update button text:
         - If more steps: `Max Fish: {current} (Next: {next.value} for {next.cost})`
         - Else: `Max Fish: {current} (Maxed)`
       - Update coin counter display.

2. **Max Depth Upgrade** (`onUpgradeMaxDepth`):
   - Similar pattern:
     - Deduct cost if enough coins.
     - Update `game.maxDepth`.
     - Update button text.
   - Depth values: 5m (base), then 10, 15, 20, 30.

3. **Constraints**:
   - Upgrades only allowed in `PRE_ROUND`.
   - Disable buttons (add `disabled` attribute) if not enough coins or maxed.

### 4.12 Game Over Screen

1. **enterGameOver()**:
   - `game.state = GameState.GAME_OVER;`
   - Show `end-screen` overlay:
     ```js
     dom.endScreen.classList.remove('hidden');
     dom.endContent.innerHTML = `
       <h2>Fishing Complete!</h2>
       <p>Total Coins: ${game.coins}</p>
       <p>Thanks for playing!</p>
     `;
     ```
   - Optionally show a static CTA button (non-functional for this assignment).

---

## 5. Implementation Order Checklist

1. **Scaffold**
   - Create HTML skeleton with all containers and IDs.
   - Basic CSS to see layout boxes.
   - Minimal JS to log state transitions.

2. **Core Loop & State Machine**
   - Implement `GameState`, `game` object.
   - Implement `gameLoop` and `update(dt)` stub.
   - Implement transitions `PRE_ROUND → GAUGE_AIM → DESCENDING → AT_DEPTH_PAUSE → ASCENDING → SURFACE_SUMMARY → ROUND_END → PRE_ROUND/GAME_OVER`.

3. **Gauge & Depth Selection**
   - Implement gauge pointer motion and click-to-stop.
   - Map pointer to depth.
   - Log chosen depth.

4. **Hook & Camera**
   - Implement hook descent and ascent with camera following.
   - Visualize hook moving in scene.

5. **Fish Spawning & Rendering**
   - Implement fish entity creation and DOM positioning.
   - Render fish at various depths.

6. **Player Control & Collision**
   - Implement horizontal drag control.
   - Implement collision detection and catching logic.
   - Attach caught fish to hook visually.
   - Fish counter and bar updates.

7. **Capacity & Fast Ascent**
   - Enforce max fish per throw.
   - Increase ascent speed when full.
   - Ensure no new fish caught after full.

8. **Counters Swap & Tutorial**
   - Implement coin/fish counter swapping at start/end of fishing.
   - Implement first-round tutorial overlay and pause.

9. **Summary & Coin Burst**
   - Implement surface summary sequence:
     - Fish jump animations.
     - Value labels and rarity text.
     - Coin burst visuals.
   - Implement total coins calculation and counter animation.

10. **Upgrades**
    - Implement upgrade buttons, costs, and effects on `maxFish` and `maxDepth`.
    - Disable when not affordable or maxed.

11. **Game Over**
    - Implement final end screen after 3 rounds.

12. **Polish**
    - Tune speeds, timings, and easing.
    - Add simple CSS transitions for smoother motion.
    - Ensure touch support for mobile.
    - Optimize DOM usage (re-use elements where possible).

This plan yields a fully self-contained playable in a single HTML file, with clear separation of concerns (state machine, entities, UI) and straightforward DOM-based “3D” visuals.

Response
```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<title>Fishing In The Deep</title>
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no" />
<style>
  * {
    box-sizing: border-box;
    margin: 0;
    padding: 0;
  }
  html, body {
    width: 100%;
    height: 100%;
    background: #111;
    font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    color: #fff;
    overflow: hidden;
  }
  #game-root {
    position: absolute;
    inset: 0;
    margin: auto;
    width: min(100vw, 56.25vh); /* 9:16 */
    height: min(177.78vw, 100vh);
    background: radial-gradient(circle at top, #4fc3f7 0%, #01579b 40%, #001b3d 100%);
    border-radius: 12px;
    overflow: hidden;
    box-shadow: 0 0 30px rgba(0,0,0,0.7);
  }

  /* HUD */
  #hud {
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    padding: 8px 10px;
    display: flex;
    flex-direction: column;
    gap: 6px;
    z-index: 20;
    pointer-events: none;
  }
  #top-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
  .pill {
    background: rgba(0,0,0,0.55);
    border-radius: 999px;
    padding: 4px 10px;
    font-size: 12px;
    display: inline-flex;
    align-items: center;
    gap: 6px;
    pointer-events: auto;
  }
  #coin-counter::before {
    content: "💰";
    font-size: 13px;
  }
  #fish-counter::before {
    content: "🎣";
    font-size: 13px;
  }
  #fish-bar {
    position: relative;
    width: 70px;
    height: 6px;
    border-radius: 999px;
    background: rgba(255,255,255,0.15);
    overflow: hidden;
  }
  #fish-bar-fill {
    position: absolute;
    inset: 0;
    width: 0%;
    background: linear-gradient(90deg, #81c784, #ffee58);
    transition: width 0.15s linear;
  }
  #upgrades {
    display: flex;
    gap: 4px;
    justify-content: space-between;
  }
  #upgrades button {
    flex: 1;
    font-size: 10px;
    padding: 4px 6px;
    border-radius: 999px;
    border: none;
    background: rgba(0,0,0,0.6);
    color: #fff;
    cursor: pointer;
    pointer-events: auto;
    white-space: nowrap;
  }
  #upgrades button:disabled {
    opacity: 0.4;
    cursor: default;
  }

  /* Play + Gauge */
  #play-area {
    display: flex;
    justify-content: center;
    margin-top: 2px;
  }
  #play-button {
    position: relative;
    display: inline-flex;
    flex-direction: column;
    align-items: center;
    gap: 4px;
    padding: 4px 10px 6px;
    border-radius: 999px;
    border: none;
    background: linear-gradient(135deg, #ffb74d, #f57c00);
    color: #222;
    font-weight: 600;
    font-size: 12px;
    cursor: pointer;
    pointer-events: auto;
    box-shadow: 0 2px 6px rgba(0,0,0,0.4);
  }
  #gauge {
    width: 120px;
    height: 14px;
    display: flex;
    align-items: center;
    justify-content: center;
  }
  #gauge-track {
    position: relative;
    width: 100%;
    height: 4px;
    border-radius: 999px;
    background: linear-gradient(90deg, #ef5350, #ffee58, #66bb6a);
    overflow: hidden;
  }
  #gauge-pointer {
    position: absolute;
    top: -3px;
    width: 6px;
    height: 10px;
    border-radius: 3px;
    background: #fff;
    box-shadow: 0 0 4px rgba(0,0,0,0.8);
    transform: translateX(0);
    transition: transform 0.03s linear;
  }

  /* Water / Scene */
  #water-container {
    position: absolute;
    left: 0;
    right: 0;
    top: 70px;
    bottom: 0;
    overflow: hidden;
    perspective: 800px;
  }
  #scene {
    position: relative;
    width: 100%;
    height: 3000px; /* large vertical space */
    transform-style: preserve-3d;
  }

  /* Fisherman / boat */
  #fisherman {
    position: absolute;
    top: 0;
    left: 50%;
    transform: translateX(-50%);
    width: 80px;
    height: 40px;
  }
  #boat {
    position: absolute;
    bottom: 0;
    left: 50%;
    width: 80px;
    height: 18px;
    transform: translateX(-50%);
    background: linear-gradient(180deg, #6d4c41, #3e2723);
    border-radius: 0 0 40px 40px;
    box-shadow: 0 4px 6px rgba(0,0,0,0.5);
  }
  #sailor-body {
    position: absolute;
    bottom: 12px;
    left: 50%;
    width: 18px;
    height: 18px;
    transform: translateX(-50%);
    background: linear-gradient(180deg, #90caf9, #1976d2);
    border-radius: 4px;
  }
  #sailor-head {
    position: absolute;
    bottom: 28px;
    left: 50%;
    width: 14px;
    height: 14px;
    transform: translateX(-50%);
    background: #ffcc80;
    border-radius: 50%;
    box-shadow: 0 0 0 2px rgba(0,0,0,0.2);
  }

  /* Hook */
  #hook {
    position: absolute;
    top: 30px;
    left: 50%;
    width: 2px;
    height: 40px;
    background: linear-gradient(180deg, #cfd8dc, #90a4ae);
    transform: translateX(-50%);
    transform-origin: top center;
  }
  #hook::after {
    content: "";
    position: absolute;
    bottom: -6px;
    left: -3px;
    width: 8px;
    height: 8px;
    border: 2px solid #cfd8dc;
    border-top-color: transparent;
    border-left-color: transparent;
    border-radius: 50%;
    transform: rotate(45deg);
  }

  /* Fish */
  .fish {
    position: absolute;
    width: 32px;
    height: 18px;
    border-radius: 999px;
    box-shadow: 0 0 6px rgba(0,0,0,0.6);
  }
  .fish::after {
    content: "";
    position: absolute;
    right: -8px;
    top: 50%;
    width: 0;
    height: 0;
    border-top: 6px solid transparent;
    border-bottom: 6px solid transparent;
    border-left: 10px solid currentColor;
    transform: translateY(-50%);
  }
  .fish.shallow {
    background: #4fc3f7;
    color: #4fc3f7;
  }
  .fish.mid {
    background: #81c784;
    color: #81c784;
  }
  .fish.deep {
    background: #ffb74d;
    color: #ffb74d;
  }
  .fish.abyss {
    background: #ce93d8;
    color: #ce93d8;
  }

  /* Overlays */
  .overlay {
    position: absolute;
    inset: 0;
    background: rgba(0,0,0,0.55);
    display: flex;
    align-items: center;
    justify-content: center;
    text-align: center;
    padding: 16px;
    z-index: 30;
  }
  .overlay.hidden {
    display: none;
  }
  #tutorial {
    font-size: 16px;
    font-weight: 600;
  }
  #summary-content, #end-content {
    background: rgba(0,0,0,0.8);
    padding: 12px 16px;
    border-radius: 10px;
    font-size: 14px;
  }
  #summary-content h2,
  #end-content h2 {
    font-size: 18px;
    margin-bottom: 6px;
  }

  /* Popups / coins */
  .fish-value-pop {
    position: absolute;
    font-size: 11px;
    font-weight: 600;
    color: #fffde7;
    text-shadow: 0 0 4px rgba(0,0,0,0.9);
    animation: popUp 0.6s ease-out forwards;
    pointer-events: none;
    z-index: 40;
  }
  .rarity-label {
    display: block;
    font-size: 9px;
    opacity: 0.9;
  }
  @keyframes popUp {
    0% { transform: translate(-50%, 0); opacity: 0; }
    20% { opacity: 1; }
    100% { transform: translate(-50%, -24px); opacity: 0; }
  }

  .coin-burst-coin {
    position: absolute;
    width: 10px;
    height: 10px;
    border-radius: 50%;
    background: radial-gradient(circle at 30% 30%, #fff9c4 0%, #fdd835 40%, #f9a825 100%);
    box-shadow: 0 0 4px rgba(0,0,0,0.7);
    animation: coinBurst 0.7s ease-out forwards;
    pointer-events: none;
    z-index: 35;
  }
  @keyframes coinBurst {
    0% { transform: translate(0,0) scale(0.5); opacity: 1; }
    100% { transform: translate(0,-40px) scale(1); opacity: 0; }
  }

  .hidden {
    display: none !important;
  }
</style>
</head>
<body>
<div id="game-root">
  <div id="hud">
    <div id="top-row">
      <div id="coin-counter" class="pill">100</div>
      <div id="fish-counter" class="pill hidden">
        <span id="fish-count-text">0</span>/<span id="fish-count-max">6</span>
        <div id="fish-bar"><div id="fish-bar-fill"></div></div>
      </div>
    </div>
    <div id="upgrades">
      <button id="upgrade-max-fish">Max Fish: 6 (Next: 7 for 50)</button>
      <button id="upgrade-max-depth">Max Depth: 5m (Next: 10m for 50)</button>
    </div>
    <div id="play-area">
      <button id="play-button">
        <div id="gauge">
          <div id="gauge-track">
            <div id="gauge-pointer"></div>
          </div>
        </div>
        <span id="play-label">Play</span>
      </button>
    </div>
  </div>

  <div id="water-container">
    <div id="scene">
      <div id="fisherman">
        <div id="boat"></div>
        <div id="sailor-body"></div>
        <div id="sailor-head"></div>
      </div>
      <div id="hook"></div>
      <!-- fish elements appended dynamically -->
    </div>
  </div>

  <div id="tutorial" class="overlay hidden">
    Move the hook left and right to catch fish!
  </div>

  <div id="summary" class="overlay hidden">
    <div id="summary-content">
      <h2>Catch Summary</h2>
      <p id="summary-text"></p>
    </div>
  </div>

  <div id="end-screen" class="overlay hidden">
    <div id="end-content">
      <h2>Fishing Complete!</h2>
      <p id="end-text"></p>
      <p style="margin-top:8px;font-size:12px;opacity:0.8;">Thanks for playing!</p>
    </div>
  </div>
</div>

<script>
(function() {
  const GameState = {
    PRE_ROUND: 'PRE_ROUND',
    GAUGE_AIM: 'GAUGE_AIM',
    DESCENDING: 'DESCENDING',
    AT_DEPTH_PAUSE: 'AT_DEPTH_PAUSE',
    ASCENDING: 'ASCENDING',
    SURFACE_SUMMARY: 'SURFACE_SUMMARY',
    ROUND_END: 'ROUND_END',
    GAME_OVER: 'GAME_OVER'
  };

  const pxPerMeter = 40;
  const WORLD_WIDTH = 10; // meters
  const CATCH_RADIUS = 0.9; // meters

  const valueByTier = { shallow: 5, mid: 10, deep: 20, abyss: 40 };
  const rarityLabelsByTier = {
    shallow: null,
    mid: 'Nice!',
    deep: 'Rare!',
    abyss: 'Legendary!'
  };

  const game = {
    state: GameState.PRE_ROUND,
    round: 1,
    maxRounds: 3,
    coins: 100,

    maxFish: 6,
    maxDepth: 5,

    maxFishUpgradeIndex: 0,
    maxFishUpgradeSteps: [
      { value: 7, cost: 50 },
      { value: 8, cost: 100 },
      { value: 9, cost: 200 },
      { value: 10, cost: 400 }
    ],
    maxDepthUpgradeIndex: 0,
    maxDepthUpgradeSteps: [
      { value: 10, cost: 50 },
      { value: 15, cost: 75 },
      { value: 20, cost: 150 },
      { value: 30, cost: 300 }
    ],

    gauge: {
      t: 0,
      position: 0.5,
      isActive: false
    },

    hook: {
      x: 0,
      y: 0,
      targetDepth: 0,
      speedDown: 6,
      speedUp: 4,
      speedUpFast: 10,
      caughtFish: [],
      maxFishThisRound: 6
    },

    cameraY: 0,
    fishList: [],
    fishCaughtCount: 0,
    fishCaughtMax: 6,
    totalCoinsEarned: 0,
    hasShownTutorial: false,
    swappedCounterNearSurface: false
  };

  const dom = {
    root: document.getElementById('game-root'),
    coinCounter: document.getElementById('coin-counter'),
    fishCounter: document.getElementById('fish-counter'),
    fishCountText: document.getElementById('fish-count-text'),
    fishCountMax: document.getElementById('fish-count-max'),
    fishBarFill: document.getElementById('fish-bar-fill'),
    playButton: document.getElementById('play-button'),
    playLabel: document.getElementById('play-label'),
    gaugePointer: document.getElementById('gauge-pointer'),
    gaugeTrack: document.getElementById('gauge-track'),
    maxFishBtn: document.getElementById('upgrade-max-fish'),
    maxDepthBtn: document.getElementById('upgrade-max-depth'),
    waterContainer: document.getElementById('water-container'),
    scene: document.getElementById('scene'),
    hook: document.getElementById('hook'),
    fisherman: document.getElementById('fisherman'),
    tutorialOverlay: document.getElementById('tutorial'),
    summaryPanel: document.getElementById('summary'),
    summaryText: document.getElementById('summary-text'),
    endScreen: document.getElementById('end-screen'),
    endText: document.getElementById('end-text')
  };

  function createFish(id, x, y, depthTier) {
    return {
      id,
      x,
      y,
      width: 1.0,
      height: 0.5,
      value: valueByTier[depthTier],
      rarityLabel: rarityLabelsByTier[depthTier],
      depthTier,
      isCaught: false,
      dom: null,
      offsetIndex: 0
    };
  }

  function updateCoinDisplay() {
    dom.coinCounter.textContent = game.coins;
  }

  function updateUpgradeButtons() {
    // Max Fish
    if (game.maxFishUpgradeIndex >= game.maxFishUpgradeSteps.length) {
      dom.maxFishBtn.textContent = `Max Fish: ${game.maxFish} (Maxed)`;
      dom.maxFishBtn.disabled = true;
    } else {
      const next = game.maxFishUpgradeSteps[game.maxFishUpgradeIndex];
      dom.maxFishBtn.textContent = `Max Fish: ${game.maxFish} (Next: ${next.value} for ${next.cost})`;
      dom.maxFishBtn.disabled = (game.state !== GameState.PRE_ROUND) || game.coins < next.cost;
    }
    // Max Depth
    if (game.maxDepthUpgradeIndex >= game.maxDepthUpgradeSteps.length) {
      dom.maxDepthBtn.textContent = `Max Depth: ${game.maxDepth}m (Maxed)`;
      dom.maxDepthBtn.disabled = true;
    } else {
      const nextD = game.maxDepthUpgradeSteps[game.maxDepthUpgradeIndex];
      dom.maxDepthBtn.textContent = `Max Depth: ${game.maxDepth}m (Next: ${nextD.value}m for ${nextD.cost})`;
      dom.maxDepthBtn.disabled = (game.state !== GameState.PRE_ROUND) || game.coins < nextD.cost;
    }
  }

  function setFishCounterVisible(visible) {
    if (visible) {
      dom.fishCounter.classList.remove('hidden');
      dom.coinCounter.classList.add('hidden');
    } else {
      dom.fishCounter.classList.add('hidden');
      dom.coinCounter.classList.remove('hidden');
    }
  }

  function resetFishCounter() {
    game.fishCaughtCount = 0;
    game.fishCaughtMax = game.maxFish;
    dom.fishCountText.textContent = '0';
    dom.fishCountMax.textContent = game.fishCaughtMax;
    dom.fishBarFill.style.width = '0%';
  }

  function updateHookDom() {
    const sceneRect = dom.scene.getBoundingClientRect();
    const xPx = (0.5 + game.hook.x / WORLD_WIDTH) * sceneRect.width;
    const yPx = 30 + game.hook.y * pxPerMeter;
    dom.hook.style.transform = `translate(${xPx - 1}px, ${yPx}px)`;

    // Position caught fish stacked on hook
    const baseX = xPx;
    const baseY = yPx + 20;
    game.hook.caughtFish.forEach((fish, i) => {
      const offsetY = i * 16;
      const fx = baseX - 16;
      const fy = baseY + offsetY;
      if (fish.dom) {
        fish.dom.style.transform = `translate(${fx}px, ${fy}px)`;
      }
    });
  }

  function updateCamera() {
    const hookYpx = 30 + game.hook.y * pxPerMeter;
    const viewportCenter = dom.waterContainer.clientHeight * 0.45;
    game.cameraY = Math.max(0, hookYpx - viewportCenter);
    dom.scene.style.transform = `translateY(${-game.cameraY}px)`;
  }

  function clearFishDom() {
    game.fishList.forEach(f => {
      if (f.dom && f.dom.parentNode) f.dom.parentNode.removeChild(f.dom);
    });
    game.fishList.length = 0;
  }

  function positionFishDom(fish) {
    const sceneRect = dom.scene.getBoundingClientRect();
    const xPx = (0.5 + fish.x / WORLD_WIDTH) * sceneRect.width;
    const yPx = 30 + fish.y * pxPerMeter;
    fish.dom.style.transform = `translate(${xPx - 16}px, ${yPx - 9}px)`;
  }

  function spawnFishForRound() {
    clearFishDom();
    const maxDepth = game.maxDepth;
    const count = Math.floor(12 + maxDepth * 0.8);
    for (let i = 0; i < count; i++) {
      const y = 1 + Math.random() * (maxDepth - 0.5);
      const x = (Math.random() - 0.5) * WORLD_WIDTH * 0.9;
      let tier = 'shallow';
      if (y >= 25) tier = 'abyss';
      else if (y >= 15) tier = 'deep';
      else if (y >= 5) tier = 'mid';
      const fish = createFish(i, x, y, tier);
      const el = document.createElement('div');
      el.className = 'fish ' + tier;
      fish.dom = el;
      dom.scene.appendChild(el);
      positionFishDom(fish);
      game.fishList.push(fish);
    }
  }

  function enterPreRound() {
    game.state = GameState.PRE_ROUND;
    dom.playLabel.textContent = `Play (Round ${game.round}/${game.maxRounds})`;
    game.hook.x = 0;
    game.hook.y = 0;
    game.hook.caughtFish = [];
    game.swappedCounterNearSurface = false;
    updateHookDom();
    updateCamera();
    setFishCounterVisible(false);
    updateUpgradeButtons();
  }

  function startGauge() {
    if (game.state !== GameState.PRE_ROUND) return;
    game.state = GameState.GAUGE_AIM;
    game.gauge.isActive = true;
    game.gauge.t = 0;
  }

  function stopGaugeAndStartDescent() {
    if (game.state !== GameState.GAUGE_AIM) return;
    game.gauge.isActive = false;

    const minDepth = Math.max(0, game.maxDepth - 2);
    const maxDepth = game.maxDepth;
    const depth = minDepth + game.gauge.position * (maxDepth - minDepth);
    game.hook.targetDepth = Math.max(1, Math.min(maxDepth, depth));

    setFishCounterVisible(true);
    resetFishCounter();
    startDescent();
  }

  function startDescent() {
    game.state = GameState.DESCENDING;
    game.hook.y = 0;
    game.hook.x = 0;
    game.hook.caughtFish = [];
    game.hook.maxFishThisRound = game.maxFish;
    game.swappedCounterNearSurface = false;
    spawnFishForRound();
    updateHookDom();
    updateCamera();
  }

  function enterDepthPause() {
    game.state = GameState.AT_DEPTH_PAUSE;
    const pause = (game.round === 1 && !game.hasShownTutorial) ? 2.0 : 0.7;
    if (game.round === 1 && !game.hasShownTutorial) {
      dom.tutorialOverlay.classList.remove('hidden');
      game.hasShownTutorial = true;
    }
    setTimeout(() => {
      if (game.state !== GameState.AT_DEPTH_PAUSE) return;
      dom.tutorialOverlay.classList.add('hidden');
      startAscent();
    }, pause * 1000);
  }

  function startAscent() {
    game.state = GameState.ASCENDING;
    game.hook.caughtFish = [];
    resetFishCounter();
  }

  function handleCounterSwapNearSurface() {
    if (!game.swappedCounterNearSurface && game.hook.y < 1) {
      game.swappedCounterNearSurface = true;
      setFishCounterVisible(false);
      updateCoinDisplay();
    }
  }

  function catchFish(fish) {
    fish.isCaught = true;
    game.hook.caughtFish.push(fish);
    game.fishCaughtCount = game.hook.caughtFish.length;
    dom.fishCountText.textContent = game.fishCaughtCount;
    const ratio = game.fishCaughtCount / game.fishCaughtMax;
    dom.fishBarFill.style.width = (ratio * 100) + '%';

    // Attach DOM to hook stack handled in updateHookDom

    // Value popup
    const popup = document.createElement('div');
    popup.className = 'fish-value-pop';
    popup.innerHTML = `+${fish.value}<span class="rarity-label">${fish.rarityLabel || ''}</span>`;
    dom.root.appendChild(popup);

    const hookRect = dom.hook.getBoundingClientRect();
    const rootRect = dom.root.getBoundingClientRect();
    popup.style.left = (hookRect.left + hookRect.width / 2 - rootRect.left) + 'px';
    popup.style.top = (hookRect.top - rootRect.top - 10) + 'px';

    popup.addEventListener('animationend', () => {
      if (popup.parentNode) popup.parentNode.removeChild(popup);
    });
  }

  function checkFishCollisions() {
    if (game.state !== GameState.ASCENDING) return;
    if (game.hook.caughtFish.length >= game.hook.maxFishThisRound) return;

    for (const fish of game.fishList) {
      if (fish.isCaught) continue;
      const dx = fish.x - game.hook.x;
      const dy = fish.y - game.hook.y;
      const dist = Math.sqrt(dx * dx + dy * dy);
      if (dist < CATCH_RADIUS) {
        catchFish(fish);
        if (game.hook.caughtFish.length >= game.hook.maxFishThisRound) break;
      }
    }
  }

  function onHookSurface() {
    game.state = GameState.SURFACE_SUMMARY;
    setFishCounterVisible(false);
    updateCoinDisplay();
    startSummarySequence();
  }

  function animateCounter(start, end, duration, onUpdate, onComplete) {
    const startTime = performance.now();
    function step(now) {
      const t = Math.min(1, (now - startTime) / (duration * 1000));
      const value = start + (end - start) * t;
      onUpdate(value);
      if (t < 1) {
        requestAnimationFrame(step);
      } else if (onComplete) {
        onComplete();
      }
    }
    requestAnimationFrame(step);
  }

  function spawnCoinBurst(x, y, count) {
    for (let i = 0; i < count; i++) {
      const coin = document.createElement('div');
      coin.className = 'coin-burst-coin';
      coin.style.left = x + (Math.random() * 18 - 9) + 'px';
      coin.style.top = y + (Math.random() * 10 - 5) + 'px';
      dom.root.appendChild(coin);
      coin.addEventListener('animationend', () => {
        if (coin.parentNode) coin.parentNode.removeChild(coin);
      });
    }
  }

  function startSummarySequence() {
    const caught = game.hook.caughtFish.slice();
    let roundTotal = 0;
    caught.forEach(f => roundTotal += f.value);
    game.totalCoinsEarned = roundTotal;

    if (caught.length === 0) {
      dom.summaryText.textContent = 'No fish this time. Try again!';
      dom.summaryPanel.classList.remove('hidden');
      const startCoins = game.coins;
      const endCoins = game.coins;
      animateCounter(startCoins, endCoins, 0.5, v => {
        dom.coinCounter.textContent = Math.floor(v);
      }, () => {
        setTimeout(() => {
          dom.summaryPanel.classList.add('hidden');
          endSummary();
        }, 700);
      });
      return;
    }

    let index = 0;
    function processNextFish() {
      if (index >= caught.length) {
        dom.summaryText.textContent = `You earned ${roundTotal} coins this round!`;
        dom.summaryPanel.classList.remove('hidden');
        const startCoins = game.coins;
        const endCoins = game.coins + roundTotal;
        animateCounter(startCoins, endCoins, 0.8, v => {
          dom.coinCounter.textContent = Math.floor(v);
        }, () => {
          game.coins = endCoins;
          updateUpgradeButtons();
          setTimeout(() => {
            dom.summaryPanel.classList.add('hidden');
            endSummary();
          }, 900);
        });
        return;
      }

      const fish = caught[index];
      if (fish.dom) {
        const fisherRect = dom.fisherman.getBoundingClientRect();
        const sceneRect = dom.scene.getBoundingClientRect();
        const fx = fisherRect.left + fisherRect.width * (0.3 + 0.4 * Math.random());
        const fy = fisherRect.bottom + 4 + 18 * (index % 2);
        fish.dom.style.transition = 'transform 0.4s ease-out';
        fish.dom.style.transform = `translate(${fx - sceneRect.left - 16}px, ${fy - sceneRect.top - 9}px)`;
      }

      const rootRect = dom.root.getBoundingClientRect();
      const popup = document.createElement('div');
      popup.className = 'fish-value-pop';
      popup.innerHTML = `+${fish.value}<span class="rarity-label">${fish.rarityLabel || ''}</span>`;
      dom.root.appendChild(popup);
      const fisherRect2 = dom.fisherman.getBoundingClientRect();
      popup.style.left = (fisherRect2.left + fisherRect2.width / 2 - rootRect.left) + 'px';
      popup.style.top = (fisherRect2.top - rootRect.top + 10) + 'px';
      popup.addEventListener('animationend', () => {
        if (popup.parentNode) popup.parentNode.removeChild(popup);
      });

      const coinTargetRect = dom.coinCounter.getBoundingClientRect();
      spawnCoinBurst(
        coinTargetRect.left - rootRect.left + coinTargetRect.width / 2,
        coinTargetRect.top - rootRect.top + coinTargetRect.height / 2,
        4
      );

      index++;
      setTimeout(processNextFish, 280);
    }

    processNextFish();
  }

  function endSummary() {
    game.round++;
    if (game.round > game.maxRounds) {
      enterGameOver();
    } else {
      clearFishDom();
      enterPreRound();
    }
  }

  function enterGameOver() {
    game.state = GameState.GAME_OVER;
    dom.endText.textContent = `Total Coins: ${game.coins}`;
    dom.endScreen.classList.remove('hidden');
  }

  // Event handlers
  dom.playButton.addEventListener('click', () => {
    if (game.state === GameState.PRE_ROUND) {
      startGauge();
    } else if (game.state === GameState.GAUGE_AIM) {
      stopGaugeAndStartDescent();
    }
  });

  dom.maxFishBtn.addEventListener('click', () => {
    if (game.state !== GameState.PRE_ROUND) return;
    if (game.maxFishUpgradeIndex >= game.maxFishUpgradeSteps.length) return;
    const step = game.maxFishUpgradeSteps[game.maxFishUpgradeIndex];
    if (game.coins < step.cost) return;
    game.coins -= step.cost;
    game.maxFish = step.value;
    updateCoinDisplay();
    game.maxFishUpgradeIndex++;
    updateUpgradeButtons();
  });

  dom.maxDepthBtn.addEventListener('click', () => {
    if (game.state !== GameState.PRE_ROUND) return;
    if (game.maxDepthUpgradeIndex >= game.maxDepthUpgradeSteps.length) return;
    const step = game.maxDepthUpgradeSteps[game.maxDepthUpgradeIndex];
    if (game.coins < step.cost) return;
    game.coins -= step.cost;
    game.maxDepth = step.value;
    updateCoinDisplay();
    game.maxDepthUpgradeIndex++;
    updateUpgradeButtons();
  });

  function handlePointerMove(clientX) {
    if (game.state !== GameState.ASCENDING) return;
    const rect = dom.waterContainer.getBoundingClientRect();
    const rel = (clientX - rect.left) / rect.width;
    const worldX = (rel - 0.5) * WORLD_WIDTH * 1.1;
    const half = WORLD_WIDTH / 2;
    game.hook.x = Math.max(-half, Math.min(half, worldX));
  }

  dom.waterContainer.addEventListener('pointermove', e => {
    handlePointerMove(e.clientX);
  });
  dom.waterContainer.addEventListener('touchmove', e => {
    if (e.touches && e.touches[0]) {
      handlePointerMove(e.touches[0].clientX);
    }
  }, { passive: true });

  // Main loop
  let lastTimestamp = performance.now();
  function gameLoop(timestamp) {
    const dt = (timestamp - lastTimestamp) / 1000;
    lastTimestamp = timestamp;
    update(dt);
    requestAnimationFrame(gameLoop);
  }

  function update(dt) {
    // Gauge
    if (game.state === GameState.GAUGE_AIM && game.gauge.isActive) {
      const speed = 1.2;
      game.gauge.t += dt * speed;
      const phase = game.gauge.t % 2;
      let pos;
      if (phase < 1) pos = phase;
      else pos = 2 - phase;
      game.gauge.position = pos;
      const trackWidth = dom.gaugeTrack.clientWidth || 1;
      const pointerX = pos * trackWidth;
      dom.gaugePointer.style.transform = `translateX(${pointerX - 3}px)`;
    }

    // Descent
    if (game.state === GameState.DESCENDING) {
      game.hook.y += game.hook.speedDown * dt;
      if (game.hook.y >= game.hook.targetDepth) {
        game.hook.y = game.hook.targetDepth;
        enterDepthPause();
      }
      updateHookDom();
      updateCamera();
    }

    // Ascent
    if (game.state === GameState.ASCENDING) {
      let speed = game.hook.speedUp;
      if (game.hook.caughtFish.length >= game.hook.maxFishThisRound) {
        speed = game.hook.speedUpFast;
      }
      game.hook.y -= speed * dt;
      if (game.hook.y <= 0) {
        game.hook.y = 0;
        updateHookDom();
        updateCamera();
        onHookSurface();
      } else {
        updateHookDom();
        updateCamera();
        checkFishCollisions();
        handleCounterSwapNearSurface();
      }
    }
  }

  // Init
  updateCoinDisplay();
  updateUpgradeButtons();
  enterPreRound();
  requestAnimationFrame(gameLoop);
})();
</script>
</body>
</html>
```
