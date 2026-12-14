<script setup lang="ts">
import { onMounted, onUnmounted, ref } from 'vue'

const ORIGINAL = '/images/teacher-original.png'
const POWERED = '/images/teacher-green-lantern.png'
const RADIUS = 0.105 // lens size, as a share of the portrait width
const HIDE_AFTER_TOUCH = 1500
const FADE_IN = 280 // ms
const FADE_OUT = 420

const props = defineProps<{ name: string }>()
const root = ref<HTMLElement>()
// Reports the lens in viewport pixels, so the hero can open the same window in the front headline.
const emit = defineEmits<{ lens: [x: number, y: number, radius: number, strength: number] }>()
let ready = false
let lastTouch = -Infinity
let timer = 0
let frame = 0
let previous = 0
let progress = 0 // linear fade position, eased into now.k

// Where the lens is (x, y, strength k from 0 to 1) and where it is heading.
const now = { x: 0, y: 0, k: 0 }
const goal = { x: 0, y: 0, k: 0 }
const still = window.matchMedia('(prefers-reduced-motion: reduce)')

/* Written straight to CSS variables, so following the cursor never re-renders the component. */
function paint() {
  const el = root.value
  if (!el) return
  el.style.setProperty('--x', `${now.x}px`)
  el.style.setProperty('--y', `${now.y}px`)
  const radius = now.k > 0 ? el.offsetWidth * RADIUS * (0.8 + 0.2 * now.k) : 0
  el.style.setProperty('--r', `${radius}px`)
  el.style.setProperty('--k', `${now.k}`)
  const box = el.getBoundingClientRect()
  emit('lens', box.left + now.x, box.top + now.y, radius, now.k)
}

function tick(time: number) {
  const dt = Math.min(time - previous, 50)
  previous = time
  // Frame-rate independent: the position follows closely, the fade eases in and out.
  const move = still.matches ? 1 : 1 - Math.exp(-dt / 35)
  now.x += (goal.x - now.x) * move
  now.y += (goal.y - now.y) * move
  const step = still.matches ? 1 : dt / (goal.k ? FADE_IN : FADE_OUT)
  progress = goal.k ? Math.min(progress + step, 1) : Math.max(progress - step, 0)
  now.k = progress * progress * (3 - 2 * progress)
  const settled = Math.abs(goal.x - now.x) < 0.3 && Math.abs(goal.y - now.y) < 0.3 && progress === goal.k
  if (settled) Object.assign(now, goal)
  paint()
  frame = settled ? 0 : requestAnimationFrame(tick)
}

function animate() {
  if (frame) return
  previous = performance.now()
  frame = requestAnimationFrame(tick)
}

/** x and y are relative to the portrait's top left corner, in pixels. */
function moveTo(x: number, y: number) {
  if (!ready || !root.value) return
  goal.x = x
  goal.y = y
  goal.k = 1
  // Appear where the pointer is instead of flying in from the last position.
  if (now.k < 0.05) Object.assign(now, { x, y })
  animate()
}

function follow(point: { clientX: number; clientY: number }) {
  const box = root.value!.getBoundingClientRect()
  moveTo(point.clientX - box.left, point.clientY - box.top)
}

function hide() {
  goal.k = 0
  animate()
}

// Phones send imitation mouse events after a touch. Those are ignored.
const fromTouch = () => performance.now() - lastTouch < 800
function onMouseMove(e: MouseEvent) {
  if (!fromTouch()) follow(e)
}
function onMouseLeave() {
  if (!fromTouch()) hide()
}

// Touch: tap to look through the lens, drag sideways to move it. Vertical swipes still scroll.
function onTouch(e: TouchEvent) {
  lastTouch = performance.now()
  window.clearTimeout(timer)
  follow(e.touches[0])
}
function onTouchEnd(e: TouchEvent) {
  lastTouch = performance.now()
  window.clearTimeout(timer)
  timer = window.setTimeout(hide, e.type === 'touchcancel' ? 0 : HIDE_AFTER_TOUCH)
}

// Keyboard: focusing shows the lens on the chest and the arrow keys move it.
function onFocus(e: FocusEvent) {
  const el = root.value!
  if ((e.target as HTMLElement).matches(':focus-visible')) moveTo(el.offsetWidth * 0.5, el.offsetHeight * 0.55)
}
function onKey(e: KeyboardEvent) {
  const steps: Record<string, [number, number]> = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }
  const step = steps[e.key]
  if (!step) return
  e.preventDefault()
  const el = root.value!
  const size = el.offsetWidth * 0.05
  const clamp = (v: number) => Math.min(Math.max(v, 0), el.offsetWidth)
  moveTo(clamp(goal.x + step[0] * size), clamp(goal.y + step[1] * size))
}

onMounted(async () => {
  // Decode both photos first so the lens never shows a half-loaded picture.
  await Promise.allSettled([ORIGINAL, POWERED].map((src) => Object.assign(new Image(), { src }).decode()))
  ready = true
})
onUnmounted(() => {
  cancelAnimationFrame(frame)
  window.clearTimeout(timer)
})
</script>

<template>
  <div ref="root" class="portrait">
    <img class="layer layer--original" :src="ORIGINAL" :alt="props.name" width="1024" height="1024" fetchpriority="high" />
    <img class="layer layer--powered" :src="POWERED" alt="" width="1024" height="1024" />
    <div class="glow" aria-hidden="true"><div class="glow__light" /></div>
    <button
      class="hit"
      type="button"
      aria-label="Look through the lantern lens. Use the arrow keys to move it."
      @mousemove="onMouseMove"
      @mouseleave="onMouseLeave"
      @touchstart.passive="onTouch"
      @touchmove.passive="onTouch"
      @touchend="onTouchEnd"
      @touchcancel="onTouchEnd"
      @focus="onFocus"
      @blur="hide"
      @keydown="onKey"
      @contextmenu.prevent
    />
  </div>
</template>

<style scoped>
.portrait {
  --x: 50%; --y: 55%; --r: 0px; --k: 0;
  --emerald: #19f58a;
  position: relative;
  aspect-ratio: 1;
  pointer-events: none;
}
.layer, .glow, .glow__light { position: absolute; inset: 0; width: 100%; height: 100%; }
.layer { user-select: none; }

/* The everyday photo is the base. Nothing here depends on the cursor: no mask, no state. */
.layer--original { filter: sepia(0.12) saturate(0.95) brightness(0.97); }
.layer--powered {
  opacity: var(--k);
  /* Several stops approximate a smooth curve, so the edge has no visible ring. */
  mask-image: radial-gradient(circle var(--r) at var(--x) var(--y),
    #000 50%, rgb(0 0 0 / 0.85) 61%, rgb(0 0 0 / 0.52) 74%, rgb(0 0 0 / 0.17) 87%, transparent 100%);
}

/* Emerald light, limited to the costume's own shape. */
.glow { mask: url('/images/teacher-green-lantern.png') center / 100% 100%; opacity: var(--k); }
.glow__light {
  background: radial-gradient(circle var(--r) at var(--x) var(--y),
    rgb(25 245 138 / 0.03), rgb(25 245 138 / 0.04) 45%, rgb(25 245 138 / 0.18) 64%,
    rgb(25 245 138 / 0.3) 76%, rgb(25 245 138 / 0.14) 88%, transparent 100%);
}

/* Pointer area follows the silhouette, not the empty square around it. */
.hit {
  position: absolute; inset: 0; pointer-events: auto; cursor: crosshair;
  touch-action: pan-y; -webkit-tap-highlight-color: transparent; -webkit-touch-callout: none; user-select: none;
  clip-path: polygon(35% 17%, 46% 12%, 59% 15%, 60% 37%, 68% 51%, 75% 100%, 19% 100%, 22% 62%, 28% 46%, 39% 37%, 35% 28%);
}
.hit:focus-visible { outline: none; }
</style>
