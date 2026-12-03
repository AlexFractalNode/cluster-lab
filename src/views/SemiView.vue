<script setup lang="ts">
import { computed } from 'vue'
import AccuracyStairs from '../components/AccuracyStairs.vue'
import CodePanel from '../components/CodePanel.vue'
import DigitImage from '../components/DigitImage.vue'
import { pct } from '../format'
import { stageLabels } from '../help'
import { differs, NOTEBOOK } from '../notebook'
import type { SemiResult, Stage } from '../types'
import type { LabState } from '../urlState'
import { PCT_RANGE, STAGES } from '../urlState'

// Block 2: only 50 labels – which images get them and how far they are propagated.
const props = defineProps<{
  state: LabState
  result: SemiResult | null
  history: Partial<Record<Stage, number>>
  historyPct: number | null
  busy: boolean
  error: string
}>()
const emit = defineEmits<{ set: [patch: Partial<LabState>] }>()

const verifyState = computed(() => props.error ? 'error' : !props.result || props.busy ? 'loading' : 'ready')
const notebookValue = computed(() => {
  const r = props.result
  if (!r || (r.stage === 'partial' && r.pct !== 20))
    return null
  const value = NOTEBOOK.semi[r.stage]
  return differs(r.accuracy, value) ? value : null
})
const usesRepresentatives = computed(() => props.state.stage !== 'random')
</script>

<template>
  <section class="view view--semi" data-verify-unit="view-semi" :data-verify-state="verifyState" :data-verify-error="error || undefined" :aria-busy="busy">
    <div class="view__controls">
      <fieldset>
        <legend>Welche 50 Labels – und wohin damit?</legend>
        <div class="segmented segmented--stack" role="radiogroup" aria-label="Stufe">
          <button
            v-for="s in STAGES"
            :key="s"
            type="button"
            role="radio"
            :aria-checked="state.stage === s"
            :class="{ 'is-active': state.stage === s }"
            :data-testid="`stage-${s}`"
            :title="stageLabels[s].long"
            @click="emit('set', { stage: s })"
          >{{ stageLabels[s].short }}</button>
        </div>
        <label v-if="state.stage === 'partial'" class="field field--range">
          <span>zentrumsnächste je Cluster <output data-testid="pct-value">{{ state.pct }} %</output></span>
          <input
            type="range"
            :min="PCT_RANGE.min"
            :max="PCT_RANGE.max"
            step="5"
            :value="state.pct"
            data-testid="pct"
            aria-label="Perzentil der zentrumsnächsten Punkte"
            @input="emit('set', { pct: Number(($event.target as HTMLInputElement).value) })"
          >
        </label>
        <p class="hint">{{ stageLabels[state.stage].long }}.</p>
      </fieldset>

      <dl class="kpis" data-verify-unit="semi-kpis" :data-verify-state="result ? 'ready' : 'loading'">
        <div class="kpis__main">
          <dt>Testgenauigkeit</dt>
          <dd data-testid="semi-accuracy">
            {{ pct(result?.accuracy) }}
            <small v-if="notebookValue !== null">Notebook: {{ pct(notebookValue) }}</small>
          </dd>
        </div>
        <div>
          <dt>von Hand beschriftet</dt>
          <dd>{{ result?.n_human_labels ?? '–' }}</dd>
        </div>
        <div>
          <dt>Trainingsbilder mit Label</dt>
          <dd data-testid="semi-n-labeled">{{ result?.n_labeled ?? '–' }}</dd>
        </div>
        <div>
          <dt>übertragene Labels korrekt</dt>
          <dd data-testid="semi-propagated">{{ result?.propagated_label_accuracy == null ? '–' : pct(result.propagated_label_accuracy) }}</dd>
        </div>
      </dl>
      <p v-if="state.stage === 'partial'" class="note" data-testid="note-partial">
        <b>Präzisierung:</b> Übertragene Labels fast alle richtig – trotzdem nicht besser als volle
        Übertragung ({{ pct(history.full ?? NOTEBOOK.semi.full) }}): weniger, aber sauberere Daten.
      </p>
    </div>

    <div class="view__main">
      <AccuracyStairs :values="history" :active="state.stage" :partial-pct="historyPct" @select="s => emit('set', { stage: s })" />

      <figure
        class="gallery"
        :class="{ 'is-unused': !usesRepresentatives }"
        data-verify-unit="representatives"
        :data-verify-state="result ? 'ready' : 'loading'"
        :data-verify-count="result?.representatives.length ?? 0"
      >
        <figcaption>
          Die 50 Repräsentanten (je Cluster das zentrumsnächste Bild) mit ihrem Label
          <small v-if="!usesRepresentatives">– in dieser Stufe nicht genutzt: trainiert wird mit den ersten 50 Bildern</small>
          <small v-else>– Label aus den Daten (simuliert den Menschen)</small>
        </figcaption>
        <ol v-if="result" class="gallery__grid">
          <li v-for="(img, i) in result.representatives" :key="i">
            <DigitImage :image="img" :size="30" :label="`Repräsentant ${i + 1}, Label ${result.representative_labels[i]}`" />
            <span>{{ result.representative_labels[i] }}</span>
          </li>
        </ol>
        <div v-else class="skeleton skeleton--small" aria-hidden="true" />
      </figure>
    </div>

    <CodePanel v-if="result" class="view__code" :code="result.code" :compact="state.embed" />
  </section>
</template>
