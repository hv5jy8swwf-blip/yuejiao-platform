<template>
  <div class="skeleton-card" :style="{ height }">
    <div class="skeleton-card-header" v-if="showHeader">
      <div class="skeleton-pulse skeleton-bar" style="width: 30%; height: 20px; border-radius: 4px;" />
    </div>
    <div class="skeleton-card-body">
      <div class="skeleton-pulse skeleton-bar" v-for="i in lines" :key="i"
        :style="{
          width: i === lines ? '40%' : '100%',
          height: '14px',
          borderRadius: '4px',
          marginBottom: '12px',
        }" />
    </div>
  </div>
</template>

<script setup lang="ts">
withDefaults(defineProps<{
  height?: string
  lines?: number
  showHeader?: boolean
}>(), {
  height: '200px',
  lines: 4,
  showHeader: true,
})
</script>

<style scoped>
.skeleton-card {
  background: var(--bg-card);
  border-radius: var(--radius);
  border: 1px solid var(--border-color);
  overflow: hidden;
}
.skeleton-card-header {
  padding: 16px 20px;
  border-bottom: 1px solid var(--border-color);
}
.skeleton-card-body {
  padding: 20px;
}
.skeleton-bar {
  border-radius: 4px;
}
</style>
