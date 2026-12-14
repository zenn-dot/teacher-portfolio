<script setup lang="ts">
import { reactive, ref } from 'vue'
import { api } from '../../api'
import type { Field } from './fields'

const props = defineProps<{ fields: Field[]; initial: Record<string, unknown>; save: (v: Record<string, unknown>) => Promise<void> }>()
const emit = defineEmits<{ failed: [error: unknown] }>()
const values = reactive<Record<string, any>>({ ...props.initial })
const busy = ref(false)
const message = ref('')

async function run(task: () => Promise<void>) {
  busy.value = true
  message.value = ''
  try {
    await task()
  } catch (e) {
    message.value = (e as Error).message
    emit('failed', e)
  } finally {
    busy.value = false
  }
}
const submit = () => run(async () => { await props.save({ ...values }); message.value = 'Saved.' })

function upload(key: string, event: Event) {
  const input = event.target as HTMLInputElement
  const file = input.files?.[0]
  if (!file) return
  const body = new FormData()
  body.append('file', file)
  run(async () => {
    values[key] = (await api<{ url: string }>('/admin/uploads', 'POST', body)).url
    message.value = 'Picture uploaded. Save to keep it.'
  }).finally(() => (input.value = ''))
}
</script>

<template>
  <form class="record" @submit.prevent="submit">
    <template v-for="f in fields" :key="f.key">
      <div v-if="f.type === 'image'" class="wide">
        <label>{{ f.label }}<input type="file" accept="image/png,image/jpeg,image/webp" @change="upload(f.key, $event)" /></label>
        <template v-if="values[f.key]">
          <img :src="values[f.key]" alt="Current project picture" />
          <button type="button" class="link" @click="values[f.key] = ''">Remove picture</button>
        </template>
      </div>
      <label v-else :class="{ wide: f.type === 'textarea' }">
        {{ f.label }}
        <textarea v-if="f.type === 'textarea'" v-model="values[f.key]" :required="f.required" :maxlength="f.max" rows="4" />
        <input v-else-if="f.type === 'number'" v-model.number="values[f.key]" type="number" step="1" required />
        <input v-else v-model="values[f.key]" :type="f.type ?? 'text'" :required="f.required" :maxlength="f.max" />
      </label>
    </template>
    <div class="wide row">
      <button class="btn btn--ink" :disabled="busy">Save</button>
      <slot />
      <span role="status">{{ message }}</span>
    </div>
  </form>
</template>

<style scoped>
.record { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 16px; }
.wide { grid-column: 1 / -1; }
label { display: block; font-size: 14px; font-weight: 600; }
input, textarea { display: block; width: 100%; margin-top: 4px; padding: 10px 12px; border: 1px solid #a9a9b4; border-radius: 6px; background: #fff; font-weight: 400; font-size: 16px; }
img { max-height: 140px; margin: 10px 0 4px; }
.link { text-decoration: underline; }
.row { display: flex; flex-wrap: wrap; align-items: center; gap: 16px; }
@media (max-width: 640px) { .record { grid-template-columns: minmax(0, 1fr); } }
</style>
