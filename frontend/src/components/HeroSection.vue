<script setup lang="ts">
import { computed, ref } from 'vue'
import type { Profile } from '../types'
import HeroPortrait from './HeroPortrait.vue'

const props = defineProps<{ profile: Profile }>()
const chars = computed(() => ({
  '--back': Math.max(props.profile.headline_back.length, 4),
  '--front': Math.max(props.profile.headline_front.length, 4),
}))
const year = new Date().getFullYear()

// The front headline thins out only where the lens is, so the forearm behind it can be seen.
const front = ref<HTMLElement>()
function onLens(x: number, y: number, radius: number, strength: number) {
  const word = front.value
  if (!word) return
  const box = word.getBoundingClientRect()
  // Leave the headline completely untouched unless the lens actually reaches it.
  const pad = 48 // the shadow padding around the letters does not count
  const reaches = y + radius > box.top + pad && y - radius < box.bottom - pad && x + radius > box.left && x - radius < box.right
  word.classList.toggle('is-lensed', strength > 0 && reaches)
  word.style.setProperty('--lx', `${x - box.left}px`)
  word.style.setProperty('--ly', `${y - box.top}px`)
  word.style.setProperty('--lr', `${radius}px`)
  word.style.setProperty('--lk', `${strength}`)
}
</script>

<template>
  <section id="home" class="hero" :style="chars">
    <div class="stage">
      <h1 class="sr-only">{{ profile.headline_back }} {{ profile.headline_front }}, with {{ profile.name }}</h1>
      <p class="word word--back" aria-hidden="true">{{ profile.headline_back }}</p>
      <HeroPortrait class="figure" :name="profile.name" @lens="onLens" />
      <p ref="front" class="word word--front" aria-hidden="true">{{ profile.headline_front }}</p>
      <p class="hint">
        <svg viewBox="0 0 90 50" aria-hidden="true"><path d="M86 6C60 2 30 12 8 40M8 40l2-17M8 40l17-3" /></svg>
        <span class="hint__mouse">Hover over me</span><span class="hint__touch">Tap me</span>
      </p>
      <span class="spark spark--a" aria-hidden="true" /><span class="spark spark--b" aria-hidden="true" />
    </div>
    <div class="who">
      <p class="who__name">{{ profile.name }}</p>
      <p class="who__role">{{ profile.role }}</p>
    </div>
    <div class="intro">
      <p>{{ profile.intro }}</p>
      <a class="btn btn--gold" href="#projects">See my projects</a>
      <div class="edition" aria-hidden="true"><span class="barcode" /><span>Portfolio {{ year }}</span></div>
    </div>
  </section>
</template>

<style scoped>
.hero {
  position: relative; min-height: max(100svh, 620px); overflow: hidden; overflow: clip; color: var(--paper); isolation: isolate;
  background: linear-gradient(135deg, var(--brown), #2a1c06 46%, var(--deep) 62%, #4c4222);
}
.hero::before { /* print halftone, heavier towards the floor */
  content: ''; position: absolute; inset: 0; z-index: -1;
  background: radial-gradient(rgb(246 203 69 / 0.16) 1.2px, transparent 1.6px) 0 0 / 10px 10px;
  mask-image: linear-gradient(transparent 35%, #000);
}
.stage { position: absolute; inset: 0; }
.word {
  position: absolute; left: 0; right: 0; text-align: center; white-space: nowrap; pointer-events: none;
  font: 900 1em/0.8 var(--display); text-transform: uppercase;
}
.word--back { top: 13svh; font-size: min(calc(205vw / var(--back)), 52svh); animation: rise 1s cubic-bezier(0.2, 0.8, 0.2, 1) both; }
.word--front {
  bottom: 1.5svh; z-index: 2; color: var(--gold); font-size: min(calc(170vw / var(--front)), 25svh);
  text-shadow: 0 6px 30px rgb(20 12 0 / 0.55); padding-block: 48px; margin-bottom: -48px; animation: rise 1s 0.35s cubic-bezier(0.2, 0.8, 0.2, 1) both;
}
.word--front.is-lensed {
  mask-image: radial-gradient(circle var(--lr) at var(--lx) var(--ly),
    rgb(0 0 0 / calc(1 - var(--lk) * 0.88)) 55%, #000 100%);
}
.figure {
  --size: min(96svh, 125vw); /* centred on the teacher (47% across the photo) by layout alone */
  position: absolute; bottom: 0; left: calc(50% - var(--size) * 0.47); width: var(--size); height: var(--size); z-index: 1;
  animation: appear 0.9s 0.15s ease-out backwards; /* fades in once, without moving */
}
@keyframes rise { from { translate: 0 60px; opacity: 0; } }
@keyframes appear { from { opacity: 0; } }

.who, .intro { position: absolute; z-index: 3; }
.who { left: var(--gutter); top: 61%; max-width: min(340px, 28vw); }
.who__name {
  display: inline; font: 900 clamp(2.2rem, 4.2vw, 4.2rem)/1.08 var(--display); text-transform: uppercase;
  background: var(--gold); color: var(--ink); padding: 0 0.18em; box-decoration-break: clone; overflow-wrap: anywhere;
}
.who__role { font: italic 400 clamp(1.1rem, 1.6vw, 1.5rem)/1.35 var(--serif); margin-top: 14px; }
.intro { right: var(--gutter); top: 60%; width: min(300px, 26vw); }
.intro p { margin-bottom: 20px; }
.edition { display: flex; align-items: center; gap: 12px; margin-top: 22px; font-size: 13px; }
.barcode {
  width: 70px; height: 24px;
  background: repeating-linear-gradient(90deg, currentColor 0 2px, transparent 2px 4px, currentColor 4px 5px, transparent 5px 9px, currentColor 9px 12px, transparent 12px 13px);
}

.hint { position: absolute; z-index: 3; left: calc(50% + min(19svh, 25vw)); top: 34%; font: italic 1.05rem var(--serif); pointer-events: none; }
.hint span { display: inline-block; background: var(--ink); color: var(--gold); padding: 4px 12px; rotate: -3deg; }
.hint svg { display: block; width: 74px; fill: none; stroke: var(--gold); stroke-width: 2.5; margin-left: -10px; }
.hint .hint__touch { display: none; }
@media (hover: none) { .hint .hint__mouse { display: none; } .hint .hint__touch { display: inline-block; } }

.spark {
  position: absolute; width: 56px; aspect-ratio: 1; background: #cfc6b2;
  clip-path: polygon(50% 0, 56% 44%, 100% 50%, 56% 56%, 50% 100%, 44% 56%, 0 50%, 44% 44%);
}
.spark--a { right: 9%; top: 16%; }
.spark--b { left: 9%; bottom: 14%; width: 28px; }

@media (min-width: 961px) and (max-height: 760px) and (orientation: landscape) {
  .who { top: 62%; }
  .intro { top: 59%; }
  .intro p { font-size: 15px; line-height: 1.5; margin-bottom: 14px; }
  .edition { display: none; }
}
/* Narrow or upright screens: the side columns move below the portrait. */
@media (max-width: 960px), (orientation: portrait) {
  .hero { min-height: 0; }
  .stage::after { content: ''; position: absolute; inset: auto 0 0; height: 10px; background: var(--gold); z-index: 3; }
  .stage { position: relative; height: max(78svh, 520px); }
  .word--back { top: 92px; font-size: min(calc(205vw / var(--back)), 36svh); }
  .word--front { font-size: calc(195vw / var(--front)); }
  .figure { --size: min(70svh, 135vw); }
  .hint { left: auto; right: 16px; top: auto; bottom: 34%; }
  .hint svg { width: 46px; }
  .spark--a { right: 8%; top: 36%; width: 34px; }
  .spark--b { display: none; }
  .who, .intro { position: relative; inset: auto; width: auto; max-width: none; padding: 0 var(--gutter); }
  .who { padding-top: 30px; }
  .intro { padding-top: 18px; padding-bottom: 46px; }
}
</style>
