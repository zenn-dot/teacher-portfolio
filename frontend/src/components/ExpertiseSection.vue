<script setup lang="ts">
import { ref } from 'vue'
import { vReveal } from '../composables/reveal'
import type { Skill } from '../types'

defineProps<{ skills: Skill[] }>()
const active = ref<number | null>(null)
</script>

<template>
  <section id="expertise" class="expertise">
    <header>
      <h2 v-reveal>Expertise</h2>
      <p>What I bring into the classroom. Choose a line to read more.</p>
    </header>
    <p v-if="!skills.length" class="empty">Skills will appear here soon.</p>
    <ul>
      <li v-for="skill in skills" :key="skill.id" :class="{ 'is-open': active === skill.id }">
        <button type="button" :aria-expanded="active === skill.id" @click="active = active === skill.id ? null : skill.id">
          <span class="name">{{ skill.name }}</span>
          <span class="category">{{ skill.category }}</span>
        </button>
        <div class="more"><div><p>{{ skill.description }}</p></div></div>
      </li>
    </ul>
  </section>
</template>

<style scoped>
.expertise { background: var(--ink); color: var(--paper); padding: clamp(80px, 10vw, 140px) 0; }
header { display: flex; flex-wrap: wrap; align-items: flex-end; justify-content: space-between; gap: 24px; padding: 0 var(--gutter); margin-bottom: 60px; }
h2 { font-size: clamp(4.6rem, 17vw, 17rem); line-height: 0.8; }
header p, .empty { max-width: 260px; }
.empty { padding: 0 var(--gutter); }
ul { list-style: none; }
li { border-top: 1px solid rgb(244 244 239 / 0.25); transition: background 0.3s, color 0.3s; }
li:last-child { border-bottom: 1px solid rgb(244 244 239 / 0.25); }
li:hover, li.is-open { background: var(--gold); color: var(--ink); }
button { display: flex; justify-content: space-between; align-items: baseline; gap: 20px; width: 100%; text-align: left; padding: 16px var(--gutter); }
.name { font: 900 clamp(2.4rem, 6.4vw, 6.4rem)/0.95 var(--display); text-transform: uppercase; transition: translate 0.4s cubic-bezier(0.2, 0.8, 0.2, 1); }
li:hover .name { translate: 3vw 0; }
.category { font: italic clamp(1rem, 1.8vw, 1.5rem) var(--serif); white-space: nowrap; }
.more { display: grid; grid-template-rows: 0fr; visibility: hidden; transition: grid-template-rows 0.4s, visibility 0.4s; }
.more > div { overflow: hidden; }
.more p { padding: 0 var(--gutter) 24px; max-width: 720px; font-size: 1.2rem; }
.is-open .more { grid-template-rows: 1fr; visibility: visible; }
</style>
