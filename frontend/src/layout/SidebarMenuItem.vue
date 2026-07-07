<template>
  <el-sub-menu v-if="item.children && item.children.length" :index="item.path">
    <template #title>
      <el-icon><component :is="iconComp" /></el-icon>
      <span>{{ item.menu_name }}</span>
    </template>
    <SidebarMenuItem v-for="child in item.children" :key="child.id" :item="child" />
  </el-sub-menu>
  <el-menu-item v-else :index="menuPath">
    <el-icon><component :is="iconComp" /></el-icon>
    <template #title>{{ item.menu_name }}</template>
  </el-menu-item>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import type { Component } from 'vue'
import * as ElementPlusIconsVue from '@element-plus/icons-vue'

const props = defineProps<{ item: any }>()

const menuPath = computed(() => {
  const p = props.item.path || ''
  if (p.startsWith('/admin/')) return p
  return `/admin${p}`
})

const iconComp = computed<Component>(() => {
  const iconName = props.item.icon || 'Menu'
  const pascal = toPascalCase(iconName)
  return (ElementPlusIconsVue as any)[pascal] || ElementPlusIconsVue.Menu
})

function toPascalCase(str: string) {
  return str.replace(/(^\w|-\w|_\w)/g, g => g.replace(/[-_]/g, '').toUpperCase())
}
</script>
