<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { api, ApiError, session } from '../../api'
import type { Message, Portfolio, Profile } from '../../types'
import { profileFields, resources } from './fields'
import RecordForm from './RecordForm.vue'

type Row = Record<string, any> & { id: number }

const signedIn = ref(!!session.get())
const password = ref('')
const error = ref('')
const tab = ref('profile')
const profile = ref<Profile | null>(null)
const rows = ref<Row[]>([])
const messages = ref<Message[]>([])
const adding = ref(0) // bumps to reset the "add" form
const loading = ref(false)
const resource = computed(() => resources[tab.value])
const tabs = computed(() => [['profile', 'Profile'], ...Object.entries(resources).map(([k, r]) => [k, r.label]), ['messages', 'Messages']])

function fail(e: unknown) {
  if (e instanceof ApiError && e.status === 401) {
    session.clear()
    signedIn.value = false
  }
  error.value = (e as Error).message
}

async function load() {
  const wanted = tab.value
  error.value = ''
  loading.value = true
  try {
    if (wanted === 'profile') profile.value = (await api<Portfolio>('/portfolio')).profile
    // Any protected call confirms the stored sign-in is still valid.
    const result = await api<any[]>(`/admin/${wanted === 'profile' ? 'skills' : wanted}`)
    if (wanted !== tab.value) return // the teacher already switched tabs
    if (wanted === 'messages') messages.value = result
    else if (wanted !== 'profile') rows.value = result
  } catch (e) {
    fail(e)
  } finally {
    loading.value = false
  }
}

async function signIn() {
  error.value = ''
  try {
    session.set((await api<{ token: string }>('/auth/login', 'POST', { password: password.value })).token)
    password.value = ''
    signedIn.value = true
    await load()
  } catch (e) {
    error.value = (e as Error).message
  }
}
function signOut() {
  session.clear()
  signedIn.value = false
}
function open(key: string) {
  tab.value = key
  rows.value = []
  load()
}

const blank = () => Object.fromEntries(resource.value.fields.map((f) => [f.key, f.type === 'number' ? rows.value.length : '']))
async function saveProfile(values: Record<string, unknown>) {
  profile.value = await api<Profile>('/admin/profile', 'PUT', values)
}
async function create(values: Record<string, unknown>) {
  await api(`/admin/${tab.value}`, 'POST', values)
  adding.value++
  await load()
}
async function update(id: number, values: Record<string, unknown>) {
  await api(`/admin/${tab.value}/${id}`, 'PUT', values)
}
async function remove(path: string, what: string) {
  if (!window.confirm(`Delete ${what}? This cannot be undone.`)) return
  try {
    await api(`/admin/${path}`, 'DELETE')
    await load()
  } catch (e) {
    fail(e)
  }
}
async function markRead(id: number) {
  try {
    await api(`/admin/messages/${id}/read`, 'PATCH')
    await load()
  } catch (e) {
    fail(e)
  }
}

onMounted(() => {
  document.title = 'Admin'
  if (signedIn.value) load()
})
</script>

<template>
  <main class="admin">
    <header>
      <h1>Admin</h1>
      <RouterLink to="/">View website</RouterLink>
      <button v-if="signedIn" type="button" @click="signOut">Sign out</button>
    </header>

    <form v-if="!signedIn" class="login" @submit.prevent="signIn">
      <label>Password<input v-model="password" type="password" required autocomplete="current-password" /></label>
      <button class="btn btn--ink">Sign in</button>
      <p role="alert">{{ error }}</p>
    </form>

    <template v-else>
      <nav aria-label="Admin sections">
        <button v-for="[key, label] in tabs" :key="key" type="button" :aria-current="tab === key ? 'page' : undefined" @click="open(key)">{{ label }}</button>
      </nav>
      <p v-if="error" role="alert" class="error">{{ error }}</p>
      <p v-if="loading">Loading</p>

      <RecordForm v-if="tab === 'profile' && profile" :fields="profileFields" :initial="{ ...profile }" :save="saveProfile" @failed="fail" />

      <template v-else-if="resource">
        <details v-for="row in rows" :key="`${tab}-${row.id}`">
          <summary>{{ row[resource.titleKey] }}</summary>
          <RecordForm :fields="resource.fields" :initial="row" :save="(v) => update(row.id, v)" @failed="fail">
            <button type="button" class="danger" @click="remove(`${tab}/${row.id}`, `“${row[resource.titleKey]}”`)">Delete</button>
          </RecordForm>
        </details>
        <details v-if="!loading" :key="`${tab}-new-${adding}`">
          <summary>Add a {{ resource.singular }}</summary>
          <RecordForm :fields="resource.fields" :initial="blank()" :save="create" @failed="fail" />
        </details>
      </template>

      <template v-else-if="tab === 'messages' && !loading">
        <p v-if="!messages.length">No messages yet. They arrive here from the contact form.</p>
        <article v-for="m in messages" :key="m.id" :class="{ unread: !m.is_read }">
          <p><strong>{{ m.name }}</strong> <a :href="`mailto:${m.email}`">{{ m.email }}</a></p>
          <p class="when">{{ new Date(m.created_at).toLocaleString() }}</p>
          <p class="body">{{ m.body }}</p>
          <button v-if="!m.is_read" type="button" @click="markRead(m.id)">Mark as read</button>
          <button type="button" class="danger" @click="remove(`messages/${m.id}`, `the message from ${m.name}`)">Delete</button>
        </article>
      </template>
    </template>
  </main>
</template>

<style scoped>
.admin { max-width: 860px; margin: 0 auto; padding: 32px 20px 80px; }
header { display: flex; align-items: baseline; gap: 20px; border-bottom: 5px solid var(--brown); padding-bottom: 12px; margin-bottom: 24px; }
h1 { font-size: 3.6rem; margin-right: auto; }
.login { display: grid; gap: 16px; max-width: 340px; }
.login input { display: block; width: 100%; padding: 10px 12px; border: 1px solid #a9a9b4; border-radius: 6px; }
nav { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 24px; }
nav button { padding: 6px 16px; border-radius: 99px; border: 1px solid var(--ink); }
nav button[aria-current] { background: var(--ink); color: var(--paper); }
details { border-bottom: 1px solid #c9c9d0; }
summary { cursor: pointer; padding: 16px 0; font-weight: 600; overflow-wrap: anywhere; }
details > form { padding-bottom: 24px; }
.danger { color: var(--bronze); text-decoration: underline; }
.error { color: var(--bronze); font-weight: 600; margin-bottom: 16px; }
article { padding: 18px 16px; border-bottom: 1px solid #c9c9d0; overflow-wrap: anywhere; }
article.unread { background: #fff; border-left: 5px solid var(--brown); }
article button { margin-right: 16px; text-decoration: underline; }
.when { font-size: 13px; color: #555; }
.body { white-space: pre-wrap; margin: 10px 0; }
</style>
