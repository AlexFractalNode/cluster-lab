<script setup lang="ts">
import { computed } from 'vue'
import CodePanel from '../components/CodePanel.vue'
import ConfusionHeatmap from '../components/ConfusionHeatmap.vue'
import DigitImage from '../components/DigitImage.vue'
import { pct } from '../format'
import { differs, NOTEBOOK } from '../notebook'
import type { UnsupervisedResult } from '../types'
import type { LabState } from '../urlState'
import { K_RANGE } from '../urlState'

// Block 3: KMeans on all digits without labels; each cluster gets its most frequent true digit.
const props = defineProps<{ state: LabState, result: UnsupervisedResult | null, busy: boolean, error: string }>()
const emit = defineEmits<{ set: [patch: Partial<LabState>] }>()

const verifyState = computed(() => props.error ? 'error' : !props.result || props.busy ? 'loading' : 'ready')
const notebookValue = computed(() => {
  const r = props.result
  return r && r.k === 10 && differs(r.accuracy, NOTEBOOK.unsupervised10) ? NOTEBOOK.unsupervised10 : null
})
const missingDigits = computed(() => {
  const r = props.result
  if (!r)
    return []
  return Array.from({ length: 10 }, (_, d) => d).filter(d => !r.cluster_digit.includes(d))
})
</script>

<template>
  <section class="view view--unsupervised" data-verify-unit="view-unsupervised" :data-verify-state="verifyState" :data-verify-error="error || undefined" :aria-busy="busy">
    <div class="view__controls">
      <fieldset>
        <legend>Anzahl Cluster k</legend>
        <label class="field field--range">
          <span>k (10 = so viele wie Ziffern) <output data-testid="k-value">{{ state.k }}</output></span>
          <input
            type="range"
            :min="K_RANGE.unsupervised.min"
            :max="K_RANGE.unsupervised.max"
            :value="state.k"
            data-testid="k"
            aria-label="Anzahl Cluster k"
            @input="emit('set', { k: Number(($event.target as HTMLInputElement).value) })"
          >
        </label>
      </fieldset>
      <dl class="kpis">
        <div class="kpis__main">
          <dt>richtig gruppiert</dt>
          <dd data-testid="unsupervised-accuracy">
            {{ pct(result?.accuracy) }}
            <small v-if="notebookValue !== null">Notebook: {{ pct(notebookValue) }}</small>
          </dd>
        </div>
      </dl>
      <p class="note">
        <b>Präzisierung:</b> Die Zuordnung Cluster → Ziffer wurde mit den wahren Labels auf denselben Daten
        gelernt. Das ist keine unabhängige Testgenauigkeit.
      </p>
      <p v-if="missingDigits.length" class="hint" data-testid="missing-digits">
        Keinem Cluster zugeordnet: {{ missingDigits.join(', ') }} – zwei Cluster haben dieselbe Ziffer bekommen.
      </p>
    </div>

    <div class="view__main">
      <figure class="centers" data-verify-unit="centers" :data-verify-state="result ? 'ready' : 'loading'" :data-verify-count="result?.centers.length ?? 0">
        <figcaption>Clusterzentren als Bilder – darunter die häufigste wahre Ziffer im Cluster</figcaption>
        <ol v-if="result" class="gallery__grid gallery__grid--centers">
          <li v-for="(c, i) in result.centers" :key="i">
            <DigitImage :image="c" :size="46" :label="`Zentrum ${i + 1}, zugeordnet ${result.cluster_digit[i]}`" />
            <span>{{ result.cluster_digit[i] }}</span>
          </li>
        </ol>
        <div v-else class="skeleton skeleton--small" aria-hidden="true" />
      </figure>
      <ConfusionHeatmap v-if="result" :matrix="result.confusion" />
    </div>

    <CodePanel v-if="result" class="view__code" :code="result.code" :compact="state.embed" />
  </section>
</template>
