<template>
  <div class="skeleton-table">
    <div class="skeleton-header">
      <div class="skeleton-row">
        <div class="skeleton-cell" v-for="(col, ci) in columns" :key="'h-'+ci" :style="{ width: col }">
          <div class="skeleton-pulse">&nbsp;</div>
        </div>
        <div class="skeleton-cell skeleton-actions-cell" v-if="showActions">
          <div class="skeleton-pulse">&nbsp;</div>
        </div>
      </div>
    </div>
    <div class="skeleton-body">
      <div class="skeleton-row" v-for="r in rows" :key="'r-'+r">
        <div class="skeleton-cell" v-for="(col, ci) in columns" :key="'c-'+r+'-'+ci" :style="{ width: col }">
          <div class="skeleton-pulse">&nbsp;</div>
        </div>
        <div class="skeleton-cell skeleton-actions-cell" v-if="showActions">
          <div class="skeleton-action-group">
            <div class="skeleton-pulse skeleton-action-btn">&nbsp;</div>
            <div class="skeleton-pulse skeleton-action-btn">&nbsp;</div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
withDefaults(defineProps<{
  rows?: number
  columns?: string[]
  showActions?: boolean
}>(), {
  rows: 5,
  columns: () => ['25%', '25%', '20%', '15%', '15%'],
  showActions: false,
})
</script>

<style scoped>
.skeleton-table {
  border-radius: var(--radius);
  border: 1px solid var(--border-color);
  overflow: hidden;
  background: var(--bg-card);
}

.skeleton-header {
  background: var(--table-header-bg);
  border-bottom: 1px solid var(--border-color);
}

.skeleton-row {
  display: flex;
  padding: 14px 16px;
  gap: 16px;
}

.skeleton-body .skeleton-row {
  border-bottom: 1px solid var(--border-subtle);
}

.skeleton-body .skeleton-row:last-child {
  border-bottom: none;
}

.skeleton-cell {
  flex: 1;
}

.skeleton-actions-cell {
  flex: 0 0 100px;
}

.skeleton-pulse {
  height: 16px;
  border-radius: 4px;
  width: 100%;
}

.skeleton-action-group {
  display: flex;
  gap: 8px;
}

.skeleton-action-btn {
  width: 32px;
  height: 24px;
  border-radius: 4px;
}
</style>
