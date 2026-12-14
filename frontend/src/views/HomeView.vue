<script setup lang="ts">
import { nextTick, onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { api } from '../api'
import AboutSection from '../components/AboutSection.vue'
import ContactSection from '../components/ContactSection.vue'
import ExpertiseSection from '../components/ExpertiseSection.vue'
import HeroSection from '../components/HeroSection.vue'
import ProjectsSection from '../components/ProjectsSection.vue'
import SiteNav from '../components/SiteNav.vue'
import type { Portfolio } from '../types'

const route = useRoute()
const data = ref<Portfolio | null>(null)
const error = ref('')

async function load() {
  error.value = ''
  try {
    data.value = await api<Portfolio>('/portfolio')
    document.title = `${data.value.profile.name} | ${data.value.profile.role}`
    await nextTick()
    // Sections only exist after loading, so honour a #link to one of them now.
    if (route.hash) document.getElementById(route.hash.slice(1))?.scrollIntoView()
  } catch (e) {
    error.value = (e as Error).message
  }
}
onMounted(load)
</script>

<template>
  <template v-if="data">
    <SiteNav :name="data.profile.name" />
    <main>
      <HeroSection :profile="data.profile" />
      <AboutSection :profile="data.profile" :milestones="data.milestones" />
      <ExpertiseSection :skills="data.skills" />
      <ProjectsSection :projects="data.projects" />
      <ContactSection :profile="data.profile" />
    </main>
  </template>
  <main v-else class="state" aria-live="polite">
    <template v-if="error">
      <p>{{ error }}</p>
      <button class="btn btn--gold" type="button" @click="load">Try again</button>
    </template>
    <p v-else>Loading portfolio</p>
  </main>
</template>

<style scoped>
.state { min-height: 100svh; display: grid; place-content: center; justify-items: center; gap: 20px; background: var(--brown); color: var(--paper); padding: 24px; text-align: center; }
</style>
