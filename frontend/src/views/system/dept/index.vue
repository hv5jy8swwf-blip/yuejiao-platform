<template>
  <div class="sys-page">
    <div class="page-toolbar">
      <h2 class="page-title">部门管理</h2>
      <el-button type="primary" :icon="Plus" @click="openCreate">新增部门</el-button>
    </div>
    <div class="table-card">
      <SkeletonTable v-if="loading" :rows="5" :columns="['200px', '130px', '120px', '140px', '80px']" :showActions="true" />
      <el-table v-else :data="depts" row-key="id" default-expand-all :tree-props="{ children: 'children' }" style="width: 100%" empty-text="暂无数据">
        <el-table-column prop="dept_name" label="部门名称" width="200" />
        <el-table-column prop="dept_code" label="部门编码" width="130" />
        <el-table-column prop="leader" label="负责人" width="120" />
        <el-table-column prop="phone" label="电话" width="140" />
        <el-table-column prop="status" label="状态" width="80">
          <template #default="{ row }">
            <el-tag :type="row.status === '正常' ? 'success' : 'danger'" size="small">{{ row.status }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="160" fixed="right">
          <template #default="{ row }">
            <el-button size="small" class="action-btn" @click="openEdit(row)">编辑</el-button>
            <el-button size="small" class="action-btn danger" @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <el-dialog v-model="showDialog" :title="isEdit ? '编辑部门' : '新增部门'" width="600px" class="theme-dialog" @closed="resetForm">
      <el-form ref="formRef" :model="form" :rules="rules" label-width="100px">
        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="部门名称" prop="dept_name">
              <el-input v-model="form.dept_name" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="部门编码" prop="dept_code">
              <el-input v-model="form.dept_code" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="上级部门" prop="parent_id">
          <el-tree-select
            v-model="form.parent_id"
            :data="deptTree"
            :props="{ label: 'dept_name', value: 'id', children: 'children' }"
            placeholder="无（顶级部门）" clearable check-strictly style="width: 100%"
          />
        </el-form-item>
        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="负责人" prop="leader">
              <el-input v-model="form.leader" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="电话" prop="phone">
              <el-input v-model="form.phone" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="邮箱" prop="email">
              <el-input v-model="form.email" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="排序号" prop="sort">
              <el-input-number v-model="form.sort" :min="0" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="状态" prop="status">
          <el-switch v-model="form.status" active-value="正常" inactive-value="禁用" />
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
import { ref, onMounted } from 'vue'
import { Plus } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import request from '@/api/request'
import SkeletonTable from '@/components/SkeletonTable.vue'

const depts = ref<any[]>([])
const deptTree = ref<any[]>([])
const loading = ref(true)
const showDialog = ref(false)
const isEdit = ref(false)
const editId = ref<number | null>(null)
const submitting = ref(false)
const formRef = ref()

const form = ref({
  dept_name: '', dept_code: '', parent_id: 0,
  leader: '', phone: '', email: '', sort: 0, status: '正常',
})

const rules = {
  dept_name: [{ required: true, message: '请输入部门名称', trigger: 'blur' }],
  dept_code: [{ required: true, message: '请输入部门编码', trigger: 'blur' }],
}

function resetForm() {
  form.value = { dept_name: '', dept_code: '', parent_id: 0, leader: '', phone: '', email: '', sort: 0, status: '正常' }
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
    dept_name: row.dept_name, dept_code: row.dept_code, parent_id: row.parent_id || 0,
    leader: row.leader || '', phone: row.phone || '', email: row.email || '',
    sort: row.sort || 0, status: row.status || '正常',
  }
  showDialog.value = true
}

async function handleSubmit() {
  await formRef.value.validate()
  submitting.value = true
  try {
    const payload = { ...form.value }
    if (isEdit.value && editId.value) {
      await request.put(`/system/depts/${editId.value}`, payload)
      ElMessage.success('更新成功')
    } else {
      await request.post('/system/depts', payload)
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
  ElMessageBox.confirm(`确定删除部门「${row.dept_name}」吗？`, '提示').then(async () => {
    await request.delete(`/system/depts/${row.id}`)
    ElMessage.success('删除成功')
    loadData()
  }).catch(() => {})
}

async function loadData() {
  const res = await request.get('/system/depts/tree')
  depts.value = res.data
  deptTree.value = res.data
}

onMounted(async () => {
  await loadData()
  loading.value = false
})
</script>

<style scoped>
.sys-page .table-card { min-height: 200px; }
</style>
