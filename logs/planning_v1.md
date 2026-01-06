# AI Generation Log

**Model:** GPT-5.1  
**Timestamp:** 2026-01-06 11:39:27 UTC  
**Prompt File:** planning\prompts\planning_v1.md

---

## Prompt
```markdown
# Planning Prompt v1 — Baseline (Provided by Assignment)

Your task:  
Read the PRD below and produce a detailed technical plan describing how to implement the playable in a single html format.

The plan should include:

1. Core systems and architecture.
2. Gameplay flow.
3. Entities and data.
4. Step by step implementation plan.

Output format: clear Markdown document.

## Product Requirements Document

### Fishing In The Deep - Definition

### Definitions

### ⚙️ setup

- the goal of this PA is to earn money,
- earn money by catching different fish
- the PA will have 3 rounds of fishing after the 3rd throw is done the PA will transfer to end screen
- Coin counter will be on screen initially
- Player will start with 100 coins (🪙)
- fish counter :
  - will not be on screen initially,
  - will be shown when the hook is going down, replacing the coin counter
  - it’ll start with 0, and each caught fish will add 1 to the counter, the counter will have a fill bar that will be filled relatively with each fish caught, showing the player how many fish he caught and how much is left to catch.
- the player will have two upgrade buttons that he can purchase before fishing:
  - max fish - how many fish the player can catch in a single throw
    - will start with 6 fish
    - cost: 7 fish 50🪙, 8 fish 100🪙, 9 fish 200🪙, 10 fish 400🪙
  - max depth - how deep the hook will go at “MAX” throw
    - will start with 5m
    - cost: 10m 50🪙, 15m 75🪙, 20m 150🪙, 30m 300🪙
- the play button will have a gauge that have a min-max-min setup with a slider/pointer on it , the pointer will move on the gauge from side to side in a pendulum motion slowly (ease in& out at the end of each side), where the pointer stops when the player click the play button determines how deep the hook will go
  - max depth is defined by initial setup / upgrades
  - min depth will be the max depth-2m. anything in between will be accordingly.
- fisherman and fishes need to be in 3D but no real assets are required - can be a basic 3D shape

### 🕹️ gameplay

- fishing is done by clicking the “Play” button and stopping the pointer on the gauge
- when the fishing start (player press the button), coin counter will be replaced with fish counter
- the hook is going down the selected depth (max depth is not visible in the frame at start)
- Camera following the hook until reaching the desired depth
- Once the hook reached the selected depth:
  - it will hold for a brief moment (0.5 - 1 sec),
  - the first round/fishing will have longer pause (2 seconds) to allow a short tutorial title to show up when the hook is paused, “move the hook to catch fish”, the title disappears and game resumes.
- Then the hook will start moving upwards allowing the player to drag it from side to side catching fish as the hook move to the surface
- when a fish is caught an effect will be played with a bouncy amount of the fish worth
- some fish will have an additional title pop up when they are caught like : rare!, amazing!, legendary! (higher depth better chance) etc..
- the caught fish will be hooked on the hook, showing the player his catch, in addition and the fish counter will be updated
- once the max amount of fish are caught the hook will speed up to surface, not collecting any other fish on the way,
- just before the hook+fish arrive to the surface the fish counter will be replaced by the coin counter.
- once the hook arrived to the surface:
  - the fish are being summed with a jumping animation of the fish,
  - amounts are showing for each fish and attaboys titles if they have any (rare, amazing etc),
  - a coin burst effect from each fish
- once all the fish animation are done a summery will be shown with the total amount (with a slight counter action) of the catch
  - coins will fly from the amount to the coin counter
  - coin counter is updated
  - the game reset to the next round (play button re-appears)
  
Response
```markdown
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

---

This plan yields a fully self-contained playable in a single HTML file, with clear separation of concerns (state machine, entities, UI) and straightforward DOM-based “3D” visuals.
```
