<script setup lang="ts">
import { computed } from 'vue'

// Confusion matrix as a table with shaded cells: rows = true digit, columns = assigned digit.
const props = defineProps<{ matrix: number[][] }>()
const max = computed(() => Math.max(1, ...props.matrix.flat()))
const offDiagonalMax = computed(() => {
  let best = { i: -1, j: -1, v: 0 }
  props.matrix.forEach((row, i) => row.forEach((v, j) => {
    if (i !== j && v > best.v)
      best = { i, j, v }
  }))
  return best
})
</script>

<template>
  <figure class="heatmap" data-verify-unit="confusion" :data-verify-state="matrix.length ? 'ready' : 'empty'" :data-verify-count="matrix.flat().reduce((a, b) => a + b, 0)">
    <figcaption>
      Verwechslungsmatrix <small>(Zeile = wahre Ziffer, Spalte = zugeordnete Ziffer)</small>
    </figcaption>
    <table>
      <thead>
        <tr>
          <th scope="col"><span class="sr-only">wahr \ zugeordnet</span></th>
          <th v-for="(_, j) in matrix" :key="j" scope="col">{{ j }}</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="(row, i) in matrix" :key="i">
          <th scope="row">{{ i }}</th>
          <td
            v-for="(v, j) in row"
            :key="j"
            :class="{ 'is-diag': i === j, 'is-strong': v / max > 0.5, 'is-worst': i === offDiagonalMax.i && j === offDiagonalMax.j, 'is-zero': v === 0 }"
            :style="{ '--o': (v / max).toFixed(3) }"
            :title="`wahr ${i}, zugeordnet ${j}: ${v} Bilder`"
          >{{ v }}</td>
        </tr>
      </tbody>
    </table>
    <p v-if="offDiagonalMax.v" class="hint">
      Häufigste Verwechslung: wahre {{ offDiagonalMax.i }} als {{ offDiagonalMax.j }} ({{ offDiagonalMax.v }} Bilder).
    </p>
  </figure>
</template>
