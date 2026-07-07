<template>
  <div class="sys-page">
    <div class="page-toolbar">
      <h2 class="page-title">菜单管理</h2>
      <el-button type="primary" :icon="Plus" @click="openCreate">新增菜单</el-button>
    </div>
    <div class="table-card">
      <SkeletonTable v-if="loading" :rows="5" :columns="['180px', '80px', '180px', '160px', '80px', '60px', '60px']" :showActions="true" />
      <el-table v-else :data="menus" row-key="id" default-expand-all :tree-props="{ children: 'children' }" style="width: 100%">
        <template #empty>
          <el-empty :image-size="64" description="暂无菜单数据">
            <el-button type="primary" size="small" @click="loadData">重新加载</el-button>
          </el-empty>
        </template>
        <el-table-column prop="menu_name" label="菜单名称" width="180" />
        <el-table-column prop="icon" label="图标" width="80">
          <template #default="{ row }"><el-icon><component :is="iconComp(row.icon)" /></el-icon></template>
        </el-table-column>
        <el-table-column prop="path" label="路由路径" width="180" />
        <el-table-column prop="perms" label="权限标识" width="160" />
        <el-table-column prop="menu_type" label="类型" width="80">
          <template #default="{ row }">
            <el-tag :type="menuTypeTag(row.menu_type)" size="small">{{ menuTypeLabel(row.menu_type) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="sort" label="排序" width="60" />
        <el-table-column prop="visible" label="可见" width="60">
          <template #default="{ row }">{{ row.visible ? '是' : '否' }}</template>
        </el-table-column>
        <el-table-column label="操作" width="160" fixed="right">
          <template #default="{ row }">
            <el-button size="small" class="action-btn" @click="openEdit(row)">编辑</el-button>
            <el-button size="small" class="action-btn danger" @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <el-dialog v-model="showDialog" :title="isEdit ? '编辑菜单' : '新增菜单'" width="600px" class="theme-dialog" @closed="resetForm">
      <el-form ref="formRef" :model="form" :rules="rules" label-width="110px">
        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="菜单名称" prop="menu_name">
              <el-input v-model="form.menu_name" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="类型" prop="menu_type">
              <el-select v-model="form.menu_type" style="width: 100%">
                <el-option label="目录(catalog)" value="catalog" />
                <el-option label="菜单(menu)" value="menu" />
                <el-option label="按钮(button)" value="button" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="上级菜单" prop="parent_id">
          <el-tree-select
            v-model="form.parent_id"
            :data="menuTree"
            :props="{ label: 'menu_name', value: 'id', children: 'children' }"
            placeholder="无（顶级菜单）" clearable check-strictly style="width: 100%"
          />
        </el-form-item>
        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="路由路径" prop="path">
              <el-input v-model="form.path" placeholder="/example" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="组件路径" prop="component">
              <el-input v-model="form.component" placeholder="example/index" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="权限标识" prop="perms">
              <el-input v-model="form.perms" placeholder="system:menu:list" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="图标名称" prop="icon">
              <el-input v-model="form.icon" placeholder="Menu" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="排序号" prop="sort">
              <el-input-number v-model="form.sort" :min="0" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="是否可见" prop="visible">
              <el-switch v-model="form.visible" />
            </el-form-item>
          </el-col>
        </el-row>
      </el-form>
      <template #footer>
        <el-button @click="showDialog = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="handleSubmit">确认</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, nextTick, computed } from 'vue'
import { Plus } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import * as ElementPlusIconsVue from '@element-plus/icons-vue'
import type { Component } from 'vue'
import request from '@/api/request'
import SkeletonTable from '@/components/SkeletonTable.vue'

const menus = ref<any[]>([])
const menuTree = ref<any[]>([])
const loading = ref(true)
const showDialog = ref(false)
const isEdit = ref(false)
const editId = ref<number | null>(null)
const submitting = ref(false)
const formRef = ref()

const form = ref({
  menu_name: '', menu_type: 'menu', parent_id: 0,
  path: '', component: '', perms: '', icon: '',
  sort: 0, visible: true,
})

const rules = {
  menu_name: [{ required: true, message: '请输入菜单名称', trigger: 'blur' }],
  menu_type: [{ required: true, message: '请选择类型', trigger: 'change' }],
}

function iconComp(name: string): Component {
  const pascal = name?.replace(/(^\w|-\w)/g, g => g.replace('-', '').toUpperCase()) || 'Menu'
  return (ElementPlusIconsVue as any)[pascal] || ElementPlusIconsVue.Menu
}

function menuTypeTag(type: string) {
  return { catalog: 'primary', menu: 'success', button: 'info' }[type] || 'info'
}
function menuTypeLabel(type: string) {
  return { catalog: '目录', menu: '菜单', button: '按钮' }[type] || type
}

function resetForm() {
  form.value = { menu_name: '', menu_type: 'menu', parent_id: 0, path: '', component: '', perms: '', icon: '', sort: 0, visible: true }
  editId.value = null
  formRef.value?.resetFields()
}

function openCreate() {
  isEdit.value = false
  showDialog.value = true
}

function openEdit(row: any) {
  isEdit.value = true
  editId.value = row.id
  form.value = {
    menu_name: row.menu_name, menu_type: row.menu_type, parent_id: row.parent_id || 0,
    path: row.path || '', component: row.component || '', perms: row.perms || '',
    icon: row.icon || '', sort: row.sort || 0, visible: !!row.visible,
  }
  showDialog.value = true
}

async function handleSubmit() {
  await formRef.value.validate()
  submitting.value = true
  try {
    const payload = { ...form.value }
    if (isEdit.value && editId.value) {
      await request.put(`/system/menus/${editId.value}`, payload)
      ElMessage.success('更新成功')
    } else {
      await request.post('/system/menus', payload)
      ElMessage.success('创建成功')
    }
    showDialog.value = false
    loadData()
  } catch {
    // handled by interceptor
  } finally {
    submitting.value = false
  }
}

function handleDelete(row: any) {
  ElMessageBox.confirm(`确定删除菜单「${row.menu_name}」吗？`, '提示').then(async () => {
    await request.delete(`/system/menus/${row.id}`)
    ElMessage.success('删除成功')
    loadData()
  }).catch(() => {})
}

async function loadData() {
  try {
    const res = await request.get('/system/menus/tree')
    menus.value = res.data || []
    menuTree.value = res.data || []
  } catch {
    menus.value = []
    menuTree.value = []
  }
}

onMounted(async () => {
  await loadData()
  loading.value = false
})
</script>

<style scoped>
.sys-page .table-card { min-height: 200px; }
</style>
