<script setup lang="ts">
import { computed } from 'vue'
import CodePanel from '../components/CodePanel.vue'
import DigitImage from '../components/DigitImage.vue'
import KCurve from '../components/KCurve.vue'
import { num, pct } from '../format'
import { differs, NOTEBOOK } from '../notebook'
import type { PreprocessResult } from '../types'
import type { LabState } from '../urlState'
import { K_RANGE } from '../urlState'

// Block 1: KMeans turns 64 pixels into k distances, a logistic regression learns on them.
const props = defineProps<{ state: LabState, result: PreprocessResult | null, busy: boolean, error: string }>()
const emit = defineEmits<{ set: [patch: Partial<LabState>] }>()

const verifyState = computed(() => props.error ? 'error' : !props.result || props.busy ? 'loading' : 'ready')
const bars = computed(() => {
  const d = props.result?.example.distances ?? []
  const max = Math.max(1, ...d)
  const min = Math.min(...d)
  return d.map((v, i) => ({ i, v, w: (v / max) * 100, nearest: v === min }))
})
const nb = computed(() => {
  const r = props.result
  if (!r || r.k !== 50)
    return null
  return {
    baseline: differs(r.baseline_accuracy, NOTEBOOK.baseline) ? NOTEBOOK.baseline : null,
    pipeline: differs(r.pipeline_accuracy, NOTEBOOK.pipeline50) ? NOTEBOOK.pipeline50 : null,
  }
})
</script>

<template>
  <section class="view view--preprocess" data-verify-unit="view-preprocess" :data-verify-state="verifyState" :data-verify-error="error || undefined" :aria-busy="busy">
    <div class="view__controls">
      <fieldset>
        <legend>Anzahl Cluster k</legend>
        <label class="field field--range">
          <span>k = neue Merkmale je Bild <output data-testid="k-value">{{ state.k }}</output></span>
          <input
            type="range"
            :min="K_RANGE.preprocess.min"
            :max="K_RANGE.preprocess.max"
            :value="state.k"
            data-testid="k"
            aria-label="Anzahl Cluster k"
            @input="emit('set', { k: Number(($event.target as HTMLInputElement).value) })"
          >
        </label>
        <p class="hint">Jede Änderung trainiert KMeans und die logistische Regression neu.</p>
      </fieldset>

      <table class="kpi" data-verify-unit="preprocess-kpis" :data-verify-state="result ? 'ready' : 'loading'">
        <tbody>
          <tr>
            <th scope="row">Baseline (64 Pixel)</th>
            <td data-testid="baseline">{{ pct(result?.baseline_accuracy, 2) }} <small v-if="nb?.baseline">NB {{ pct(nb.baseline, 2) }}</small></td>
          </tr>
          <tr>
            <th scope="row">Pipeline (k = {{ result?.k ?? state.k }} Abstände)</th>
            <td data-testid="pipeline">{{ pct(result?.pipeline_accuracy, 2) }} <small v-if="nb?.pipeline">NB {{ pct(nb.pipeline, 2) }}</small></td>
          </tr>
          <tr>
            <th scope="row">Fehlerreduktion</th>
            <td data-testid="error-reduction">{{ pct(result?.error_reduction) }}</td>
          </tr>
        </tbody>
      </table>
      <p class="hint" v-if="result">
        Fehler: {{ num((1 - result.baseline_accuracy) * 100) }} % → {{ num((1 - result.pipeline_accuracy) * 100) }} %
        · Rechenzeit {{ result.elapsed_ms }} ms
      </p>
    </div>

    <div class="view__main">
      <figure class="transform" data-verify-unit="distances" :data-verify-state="result ? 'ready' : 'loading'" :data-verify-count="bars.length">
        <figcaption>Vom Bild zu k Abständen <small>(ein Testbild, wahre Ziffer {{ result?.example.label ?? '–' }})</small></figcaption>
        <div v-if="result" class="transform__row">
          <DigitImage :image="result.example.image" :size="88" :label="`Testbild, Ziffer ${result.example.label}`" />
          <span class="transform__arrow" aria-hidden="true">→</span>
          <svg class="transform__bars" :viewBox="`0 0 ${bars.length * 6} 60`" preserveAspectRatio="none" role="img" :aria-label="`${bars.length} Abstände zu den Clusterzentren`">
            <rect v-for="b in bars" :key="b.i" :x="b.i * 6 + 1" :y="60 - b.w * 0.6" width="4" :height="b.w * 0.6" :class="{ 'is-nearest': b.nearest }">
              <title>Zentrum {{ b.i + 1 }}: Abstand {{ num(b.v, 1) }}</title>
            </rect>
          </svg>
        </div>
        <p class="hint">64 Pixel werden zu {{ bars.length }} Zahlen: dem Abstand zu jedem Clusterzentrum. Dunkel = nächstes Zentrum.</p>
      </figure>

      <KCurve :selected="state.k" @select="k => emit('set', { k })" />
    </div>

    <CodePanel v-if="result" class="view__code" :code="result.code" :compact="state.embed" />
  </section>
</template>
