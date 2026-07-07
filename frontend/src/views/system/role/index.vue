<template>
  <div class="sys-page">
    <div class="page-toolbar">
      <h2 class="page-title">角色管理</h2>
      <el-button type="primary" :icon="Plus" @click="openCreate">新增角色</el-button>
    </div>
    <div class="table-card">
      <SkeletonTable v-if="loading" :rows="5" :columns="['150px', '150px', '200px', '80px', '180px']" :show-actions="true" />
      <el-table v-else :data="roles" style="width: 100%" empty-text="暂无数据">
        <el-table-column prop="role_name" label="角色名称" width="150" />
        <el-table-column prop="role_code" label="角色编码" width="150" />
        <el-table-column prop="description" label="描述" min-width="200" />
        <el-table-column prop="status" label="状态" width="80">
          <template #default="{ row }">
            <el-tag :type="row.status === '正常' ? 'success' : 'danger'" size="small">{{ row.status }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="180" fixed="right">
          <template #default="{ row }">
            <el-button size="small" class="action-btn" @click="openEdit(row)">编辑</el-button>
            <el-button size="small" class="action-btn danger" @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <el-dialog v-model="showDialog" :title="isEdit ? '编辑角色' : '新增角色'" width="600px" class="theme-dialog" @closed="resetForm">
      <el-form ref="formRef" :model="form" :rules="rules" label-width="100px">
        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="角色名称" prop="role_name">
              <el-input v-model="form.role_name" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="角色编码" prop="role_code">
              <el-input v-model="form.role_code" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="描述" prop="description">
          <el-input v-model="form.description" type="textarea" :rows="2" />
        </el-form-item>
        <el-form-item label="菜单权限" prop="menu_ids">
          <el-tree
            ref="menuTreeRef"
            :data="menuTree"
            show-checkbox
            node-key="id"
            :props="{ label: 'menu_name', children: 'children' }"
            default-expand-all
            class="menu-tree"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showDialog = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="handleSubmit">确认</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, nextTick } from 'vue'
import { Plus } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import type { ElTree } from 'element-plus'
import request from '@/api/request'
import SkeletonTable from '@/components/SkeletonTable.vue'

const roles = ref<any[]>([])
const loading = ref(true)
const menuTree = ref<any[]>([])
const showDialog = ref(false)
const isEdit = ref(false)
const editId = ref<number | null>(null)
const submitting = ref(false)
const formRef = ref()
const menuTreeRef = ref<InstanceType<typeof ElTree>>()

const form = ref({ role_name: '', role_code: '', description: '', menu_ids: [] as number[] })

const rules = {
  role_name: [{ required: true, message: '请输入角色名称', trigger: 'blur' }],
  role_code: [{ required: true, message: '请输入角色编码', trigger: 'blur' }],
}

function resetForm() {
  form.value = { role_name: '', role_code: '', description: '', menu_ids: [] }
  editId.value = null
  formRef.value?.resetFields()
  menuTreeRef.value?.setCheckedKeys([])
}

function openCreate() {
  isEdit.value = false
  showDialog.value = true
}

function openEdit(row: any) {
  isEdit.value = true
  editId.value = row.id
  form.value = { role_name: row.role_name, role_code: row.role_code, description: row.description || '', menu_ids: [] }
  nextTick(() => {
    menuTreeRef.value?.setCheckedKeys(row.menu_ids || [])
  })
  showDialog.value = true
}

async function handleSubmit() {
  await formRef.value.validate()
    submitting.value = true
  try {
    const checkedKeys = menuTreeRef.value?.getCheckedKeys(false) || []
    const halfKeys = menuTreeRef.value?.getHalfCheckedKeys() || []
    const payload = { ...form.value, menu_ids: [...checkedKeys, ...halfKeys] }
    if (isEdit.value && editId.value) {
      await request.put(`/system/roles/${editId.value}`, payload)
      ElMessage.success('更新成功')
    } else {
      await request.post('/system/roles', payload)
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
  ElMessageBox.confirm(`确定删除角色「${row.role_name}」吗？`, '提示').then(async () => {
    await request.delete(`/system/roles/${row.id}`)
    ElMessage.success('删除成功')
    loadData()
  }).catch(() => {})
}

async function loadData() {
  const [roleRes, menuRes] = await Promise.all([
    request.get('/system/roles'),
    request.get('/system/menus/tree'),
  ])
  roles.value = roleRes.data
  menuTree.value = menuRes.data
}

onMounted(async () => {
  await loadData()
  loading.value = false
})
</script>

<style scoped>
.sys-page .table-card { min-height: 200px; }
</style>
