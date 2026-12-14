<script setup lang="ts">
import { reactive, ref } from 'vue'
import { api } from '../api'
import { vReveal } from '../composables/reveal'
import type { Profile } from '../types'

defineProps<{ profile: Profile }>()
const empty = () => ({ name: '', email: '', body: '', website: '' })
const form = reactive(empty())
const status = ref<'idle' | 'sending' | 'sent'>('idle')
const error = ref('')

async function send() {
  error.value = ''
  status.value = 'sending'
  try {
    await api('/messages', 'POST', form)
    Object.assign(form, empty())
    status.value = 'sent'
  } catch (e) {
    error.value = (e as Error).message
    status.value = 'idle'
  }
}
</script>

<template>
  <section id="contact" class="contact">
    <h2 v-reveal>Say hello</h2>
    <address>
      <p><a :href="`mailto:${profile.email}`">{{ profile.email }}</a></p>
      <p v-if="profile.phone"><a :href="`tel:${profile.phone.replace(/[^+\d]/g, '')}`">{{ profile.phone }}</a></p>
      <p v-if="profile.location">{{ profile.location }}</p>
    </address>
    <form @submit.prevent="send">
      <label>Your name<input v-model="form.name" required maxlength="120" autocomplete="name" /></label>
      <label>Your email<input v-model="form.email" type="email" required maxlength="254" autocomplete="email" /></label>
      <label class="wide">Your message<textarea v-model="form.body" required minlength="10" maxlength="4000" rows="4" /></label>
      <label class="sr-only" aria-hidden="true">Leave empty<input v-model="form.website" tabindex="-1" autocomplete="off" /></label>
      <div class="wide actions">
        <button class="btn btn--ink" :disabled="status === 'sending'">{{ status === 'sending' ? 'Sending' : 'Send message' }}</button>
        <p role="status">
          <template v-if="status === 'sent'">Message sent. Thank you for writing.</template>
          <template v-else>{{ error }}</template>
        </p>
      </div>
    </form>
    <footer>
      <span>{{ profile.name }}</span>
      <RouterLink to="/admin">Teacher sign in</RouterLink>
    </footer>
  </section>
</template>

<style scoped>
.contact {
  display: grid; grid-template-columns: minmax(0, 4fr) minmax(0, 7fr); gap: 50px 70px;
  background: var(--gold); color: var(--ink); padding: clamp(80px, 10vw, 140px) var(--gutter) 30px;
}
h2 { grid-column: 1 / -1; font-size: clamp(5rem, 23vw, 24rem); line-height: 0.8; white-space: nowrap; }
address { font-style: normal; font-size: 1.3rem; overflow-wrap: anywhere; }
address p { margin-bottom: 8px; }
form { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 30px; }
.wide { grid-column: 1 / -1; }
label { font: italic 1.15rem var(--serif); }
input, textarea {
  display: block; width: 100%; background: transparent; border: 0; border-bottom: 3px solid var(--ink);
  padding: 8px 0; font: 400 1.2rem var(--body); border-radius: 0; resize: vertical;
}
input:focus-visible, textarea:focus-visible { outline: none; background: var(--paper); border-bottom-color: var(--brown); }
.actions { display: flex; flex-wrap: wrap; align-items: center; gap: 20px; }
.actions p { font-weight: 600; }
footer { grid-column: 1 / -1; display: flex; justify-content: space-between; gap: 20px; margin-top: 60px; padding-top: 20px; border-top: 2px solid var(--ink); font-size: 14px; }
@media (max-width: 800px) {
  .contact { grid-template-columns: minmax(0, 1fr); }
  form { grid-template-columns: minmax(0, 1fr); }
}
</style>
