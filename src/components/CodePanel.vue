<script setup lang="ts">
import { computed, ref } from 'vue'

// The Python code that produced the shown numbers, to copy into a notebook.
const props = defineProps<{ code: string, compact?: boolean }>()
const copied = ref(false)

// On a slide there is room for a few lines only: show the statements, not the imports.
const shown = computed(() => props.compact
  ? props.code.split('\n').filter(l => l.trim() && !/^(from|import) /.test(l)).join('\n')
  : props.code)

async function copy() {
  try {
    await navigator.clipboard.writeText(props.code)
    copied.value = true
    setTimeout(() => (copied.value = false), 1500)
  }
  catch {
    copied.value = false
  }
}
</script>

<template>
  <details class="code" data-verify-unit="code" :data-verify-state="code ? 'ready' : 'empty'" :open="!compact">
    <summary>
      <h2>Ausgeführter Python-Code</h2>
      <button type="button" class="btn btn--small" @click.prevent="copy">{{ copied ? 'Kopiert' : 'Kopieren' }}</button>
    </summary>
    <pre><code>{{ shown }}</code></pre>
  </details>
</template>
