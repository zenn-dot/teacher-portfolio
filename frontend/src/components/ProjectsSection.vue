<script setup lang="ts">
import { computed, ref } from 'vue'
import { vReveal } from '../composables/reveal'
import type { Project } from '../types'

const props = defineProps<{ projects: Project[] }>()
const index = ref(0)
const current = computed<Project | undefined>(() => props.projects[index.value] ?? props.projects[0])
</script>

<template>
  <section id="projects" class="projects">
    <h2 v-reveal>Selected<br />work</h2>
    <p v-if="!current">Projects will appear here soon.</p>
    <template v-else>
      <Transition name="cut" mode="out-in">
        <article :id="`project-panel`" :key="current.id" class="screen">
          <div class="poster" :class="`poster--${index % 3}`">
            <img v-if="current.image_url" :src="current.image_url" :alt="current.title" />
            <span v-else aria-hidden="true">{{ current.title.replace(/^Sample:\s*/i, '').charAt(0) }}</span>
          </div>
          <div class="info">
            <p class="meta"><span v-if="current.kind">{{ current.kind }}</span> <span v-if="current.year">{{ current.year }}</span></p>
            <h3>{{ current.title }}</h3>
            <p>{{ current.summary }}</p>
            <p v-if="current.achievement" class="sticker">{{ current.achievement }}</p>
            <a v-if="current.link" class="btn" :href="current.link" target="_blank" rel="noopener noreferrer">Open project</a>
          </div>
        </article>
      </Transition>
      <div class="reel" role="group" aria-label="Choose a project">
        <button v-for="(p, i) in projects" :key="p.id" type="button" :aria-pressed="p.id === current.id" @click="index = i">
          {{ p.title }}
        </button>
      </div>
    </template>
  </section>
</template>

<style scoped>
.projects { background: var(--brown); color: var(--paper); padding: clamp(80px, 10vw, 140px) var(--gutter); }
h2 { font-size: clamp(5rem, 14vw, 14rem); line-height: 0.82; text-align: right; margin-bottom: -0.22em; position: relative; z-index: 1; pointer-events: none; }
.screen { display: grid; grid-template-columns: minmax(0, 5fr) minmax(0, 6fr); background: var(--ink); min-height: 520px; }
.poster { position: relative; overflow: hidden; display: grid; place-items: center; min-height: 300px; }
.poster img { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }
.poster span { font: 900 clamp(14rem, 34vw, 32rem)/0.8 var(--display); text-transform: uppercase; }
.poster::after { content: ''; position: absolute; inset: 0; background: radial-gradient(rgb(0 0 0 / 0.28) 1.5px, transparent 2px) 0 0 / 11px 11px; pointer-events: none; }
.poster--0 { background: var(--bronze); color: var(--gold); }
.poster--1 { background: var(--gold); color: var(--brown); }
.poster--2 { background: var(--paper); color: var(--bronze); }
.info { display: flex; flex-direction: column; align-items: flex-start; justify-content: flex-end; gap: 18px; padding: clamp(28px, 5vw, 70px); }
.meta { display: flex; gap: 24px; font: italic 1.15rem var(--serif); }
h3 { font-size: clamp(2.8rem, 5.6vw, 5.6rem); line-height: 0.92; }
.info > p { max-width: 520px; overflow-wrap: anywhere; }
.sticker { background: var(--gold); color: var(--ink); padding: 8px 16px; font-weight: 600; rotate: -2deg; }
.reel { display: flex; overflow-x: auto; margin-top: 26px; gap: 4px; padding: 6px 2px; }
.reel button {
  flex: 1 0 min(230px, 70%); text-align: left; padding: 16px 12px 0 0; border-top: 5px solid rgb(244 244 239 / 0.35);
  font: 900 1.6rem/1.05 var(--display); text-transform: uppercase; transition: border-color 0.3s;
}
.reel button:hover { border-color: var(--paper); }
.reel button[aria-pressed='true'] { border-color: var(--gold); color: var(--gold); }
.cut-enter-active, .cut-leave-active { transition: clip-path 0.38s cubic-bezier(0.7, 0, 0.3, 1); }
.cut-enter-from { clip-path: inset(0 100% 0 0); }
.cut-enter-to, .cut-leave-from { clip-path: inset(0 0 0 0); }
.cut-leave-to { clip-path: inset(0 0 0 100%); }
@media (max-width: 800px) {
  h2 { margin-bottom: 30px; text-align: left; }
  .screen { grid-template-columns: minmax(0, 1fr); }
}
</style>
