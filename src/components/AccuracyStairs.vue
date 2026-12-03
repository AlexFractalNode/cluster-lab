<script setup lang="ts">
import { computed } from 'vue'
import { pct } from '../format'
import { stageLabels } from '../help'
import type { Stage } from '../types'
import { STAGES } from '../urlState'

// Test accuracy of every stage computed so far, as a staircase. The axis starts at 70 %.
const props = defineProps<{ values: Partial<Record<Stage, number>>, active: Stage, partialPct: number | null }>()
const emit = defineEmits<{ select: [stage: Stage] }>()

const FLOOR = 0.7
const bars = computed(() => STAGES.map((stage) => {
  const value = props.values[stage]
  return {
    stage,
    value,
    height: value === undefined ? 0 : Math.max(2, ((value - FLOOR) / (1 - FLOOR)) * 100),
    label: stage === 'partial' && props.partialPct !== null ? `${stageLabels.partial.short} ${props.partialPct} %` : stageLabels[stage].short,
  }
}))
const count = computed(() => bars.value.filter(b => b.value !== undefined).length)
</script>

<template>
  <figure
    class="stairs"
    data-verify-unit="accuracy-stairs"
    :data-verify-state="count ? 'ready' : 'empty'"
    :data-verify-count="count"
  >
    <figcaption>Testgenauigkeit je Stufe <small>(Achse ab 70 %)</small></figcaption>
    <ol class="stairs__bars">
      <li v-for="b in bars" :key="b.stage" :class="{ 'is-active': b.stage === active, 'is-empty': b.value === undefined }">
        <button type="button" :aria-pressed="b.stage === active" :data-testid="`stair-${b.stage}`" @click="emit('select', b.stage)">
          <span class="stairs__track">
            <span class="stairs__value" :data-testid="`stair-value-${b.stage}`">{{ b.value === undefined ? '?' : pct(b.value) }}</span>
            <span class="stairs__bar" :style="{ height: `${b.height}%` }" />
          </span>
          <span class="stairs__label">{{ b.label }}</span>
        </button>
      </li>
    </ol>
  </figure>
</template>
