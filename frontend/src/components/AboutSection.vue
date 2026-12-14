<script setup lang="ts">
import { vReveal } from '../composables/reveal'
import type { Milestone, Profile } from '../types'

defineProps<{ profile: Profile; milestones: Milestone[] }>()
</script>

<template>
  <section id="about" class="about">
    <h2 v-reveal>About<br />me</h2>
    <div class="photo">
      <img src="/images/teacher-original.png" alt="" loading="lazy" width="1024" height="1024" />
    </div>
    <div class="text">
      <p class="lead">{{ profile.about_intro }}</p>
      <p>{{ profile.about_background }}</p>
    </div>
    <figure class="philosophy">
      <blockquote>“{{ profile.philosophy }}”</blockquote>
      <figcaption>My teaching philosophy</figcaption>
    </figure>
    <ol v-if="milestones.length" class="path" aria-label="Background">
      <li v-for="m in milestones" :key="m.id">
        <span class="path__period">{{ m.period }}</span>
        <h3>{{ m.title }}</h3>
        <p>{{ m.description }}</p>
      </li>
    </ol>
  </section>
</template>

<style scoped>
.about {
  display: grid; grid-template-columns: repeat(12, minmax(0, 1fr)); column-gap: 24px; align-items: start;
  padding: clamp(80px, 11vw, 160px) var(--gutter); background: var(--paper);
}
h2 { grid-column: 1 / 8; grid-row: 1; font-size: clamp(6rem, 21vw, 21rem); color: var(--brown); line-height: 0.8; }
.photo {
  grid-column: 8 / 13; grid-row: 1 / span 2; position: relative; aspect-ratio: 4 / 5; margin-top: 30px;
  background: var(--gold); overflow: hidden; rotate: 2.5deg;
}
.photo img { position: absolute; bottom: 0; left: 50%; max-width: none; height: 108%; translate: -47% 0; }
.text { grid-column: 2 / 7; grid-row: 2; margin-top: 56px; }
.lead { font-size: 1.45rem; line-height: 1.45; margin-bottom: 20px; }
.philosophy { grid-column: 1 / 11; margin-top: clamp(70px, 9vw, 130px); }
blockquote { font: italic 400 clamp(2rem, 4.6vw, 4.4rem)/1.18 var(--serif); text-indent: -0.4em; }
figcaption { display: inline-block; margin-top: 26px; padding: 4px 14px; background: var(--gold); rotate: -1.5deg; }
.path {
  grid-column: 1 / -1; list-style: none; display: grid; grid-auto-flow: column; grid-auto-columns: minmax(0, 1fr);
  margin-top: clamp(70px, 9vw, 120px); border-top: 4px solid var(--ink);
}
.path li { position: relative; padding: 26px 26px 0 0; }
.path li:nth-child(even) { padding-top: 70px; }
.path li::before { content: ''; position: absolute; top: -12px; left: 0; width: 20px; height: 20px; background: var(--bronze); rotate: 45deg; }
.path__period { font: italic 1.2rem var(--serif); color: var(--bronze); }
.path h3 { font-size: 2.2rem; line-height: 1; margin: 6px 0 10px; }
@media (max-width: 800px) {
  h2, .photo, .text, .philosophy { grid-column: 1 / -1; grid-row: auto; }
  .photo { margin: 34px 6px 0; }
  .text { margin-top: 42px; }
  .path { grid-auto-flow: row; border-top: 0; border-left: 4px solid var(--ink); }
  .path li, .path li:nth-child(even) { padding: 0 0 36px 28px; }
  .path li::before { top: 4px; left: -12px; }
}
</style>
