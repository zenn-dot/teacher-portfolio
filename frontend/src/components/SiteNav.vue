<script setup lang="ts">
import { onMounted, onUnmounted, ref } from 'vue'

defineProps<{ name: string }>()
const links = ['home', 'about', 'expertise', 'projects', 'contact']
const open = ref(false)
const scrolled = ref(false)
const onScroll = () => (scrolled.value = window.scrollY > 40)
onMounted(() => { onScroll(); window.addEventListener('scroll', onScroll, { passive: true }) })
onUnmounted(() => window.removeEventListener('scroll', onScroll))
</script>

<template>
  <header class="nav" :class="{ 'is-solid': scrolled || open }" @keydown.esc="open = false">
    <a class="nav__mark" href="#home">{{ name }}</a>
    <button class="nav__toggle" type="button" :aria-expanded="open" aria-controls="menu" @click="open = !open">
      {{ open ? 'Close' : 'Menu' }}
    </button>
    <nav id="menu" :class="{ 'is-open': open }" aria-label="Sections">
      <a v-for="link in links" :key="link" :href="`#${link}`" @click="open = false">{{ link[0].toUpperCase() + link.slice(1) }}</a>
    </nav>
  </header>
</template>

<style scoped>
.nav {
  position: fixed; inset: 0 0 auto; z-index: 20; display: flex; justify-content: space-between; align-items: center; gap: 16px;
  padding: 18px var(--gutter); color: var(--paper); border-bottom: 1px solid rgb(246 243 236 / 0.14); transition: background 0.3s, padding 0.3s;
}
.nav.is-solid { background: var(--ink); padding-block: 10px; }
.nav__mark { font: 900 1.6rem/1 var(--display); text-transform: uppercase; text-decoration: none; overflow: hidden; white-space: nowrap; text-overflow: ellipsis; }
nav { display: flex; gap: 6px; }
nav a { text-decoration: none; padding: 6px 14px; border-radius: 99px; transition: background 0.2s, color 0.2s; }
nav a:hover { background: var(--gold); color: var(--ink); }
.nav__toggle { display: none; border: 2px solid currentColor; border-radius: 99px; padding: 4px 16px; }
@media (max-width: 720px) {
  .nav__toggle { display: block; }
  nav { display: none; position: absolute; top: 100%; left: 0; right: 0; flex-direction: column; background: var(--ink); padding: 8px var(--gutter) 22px; }
  nav.is-open { display: flex; }
  nav a { font: 900 2.4rem/1.2 var(--display); text-transform: uppercase; padding: 2px 0; }
}
</style>
