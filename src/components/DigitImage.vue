<script setup lang="ts">
import { computed } from 'vue'

// An 8×8 digit from load_digits: 64 grey values 0 (white) … 16 (black).
const props = withDefaults(defineProps<{ image: number[], size?: number, label?: string }>(), { size: 40, label: 'Ziffernbild' })
const cells = computed(() => props.image.map((v, i) => ({ x: i % 8, y: Math.floor(i / 8), o: Math.min(1, Math.max(0, v / 16)) })))
</script>

<template>
  <svg class="digit" :width="size" :height="size" viewBox="0 0 8 8" role="img" :aria-label="label" shape-rendering="crispEdges">
    <rect width="8" height="8" class="digit__paper" />
    <rect v-for="c in cells" :key="`${c.x}-${c.y}`" :x="c.x" :y="c.y" width="1" height="1" class="digit__ink" :fill-opacity="c.o" />
  </svg>
</template>
