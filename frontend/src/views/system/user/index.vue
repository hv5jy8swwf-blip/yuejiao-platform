<template>
  <div class="sys-page">
    <div class="page-toolbar">
      <h2 class="page-title">用户管理</h2>
      <el-button type="primary" :icon="Plus" @click="showCreate = true">新增用户</el-button>
    </div>
    <div class="table-card">
      <SkeletonTable v-if="loading" :rows="5" :columns="['120px', '120px', '100px', '140px', '180px', '80px']" />
      <el-table v-else :data="users" style="width: 100%" empty-text="暂无数据">
        <el-table-column prop="username" label="用户名" width="120" />
        <el-table-column prop="real_name" label="姓名" width="120" />
        <el-table-column prop="user_type" label="类型" width="100">
          <template #default="{ row }">
            <el-tag :type="userTypeTag(row.user_type)" size="small">{{ userTypeLabel(row.user_type) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="phone" label="手机号" width="140">
          <template #default="{ row }">
            {{ maskPhone(row.phone) }}
          </template>
        </el-table-column>
        <el-table-column prop="email" label="邮箱" min-width="180" />
        <el-table-column prop="status" label="状态" width="80">
          <template #default="{ row }">
            <span :class="['status-tag', row.status === '正常' ? 'status-success' : 'status-danger']">{{ row.status }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="create_time" label="创建时间" width="180" />
      </el-table>
    </div>

    <el-dialog v-model="showCreate" title="新增用户" width="600px" class="theme-dialog" @closed="resetForm">
      <el-form ref="formRef" :model="form" :rules="rules" label-width="100px">
        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="用户名" prop="username">
              <el-input v-model="form.username" placeholder="4-50个字符" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="密码" prop="password">
              <el-input v-model="form.password" type="password" placeholder="6-50个字符" show-password />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="真实姓名" prop="real_name">
              <el-input v-model="form.real_name" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="用户类型" prop="user_type">
              <el-select v-model="form.user_type" style="width: 100%">
                <el-option label="管理员" value="ADMIN" />
                <el-option label="员工" value="EMPLOYEE" />
                <el-option label="学生" value="STUDENT" />
                <el-option label="个人客户" value="VISITOR" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item v-if="form.user_type === 'EMPLOYEE'" label="员工角色" prop="employee_role">
          <el-radio-group v-model="form.employee_role">
            <el-radio value="admin">超级管理</el-radio>
            <el-radio value="manager">部门经理</el-radio>
            <el-radio value="staff">普通员工</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="手机号" prop="phone">
              <el-input v-model="form.phone" maxlength="11" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="邮箱" prop="email">
              <el-input v-model="form.email" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="部门" prop="dept_id">
          <el-tree-select
            v-model="form.dept_id"
            :data="deptTree"
            :props="{ label: 'dept_name', value: 'id' }"
            placeholder="选择部门"
            clearable
            style="width: 100%"
            check-strictly
          />
        </el-form-item>
        <el-form-item label="角色" prop="role_ids">
          <el-select v-model="form.role_ids" multiple placeholder="选择角色" style="width: 100%">
            <el-option v-for="r in roles" :key="r.id" :label="r.role_name" :value="r.id" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreate = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="handleCreate">确认创建</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { Plus } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import request from '@/api/request'
import SkeletonTable from '@/components/SkeletonTable.vue'

const users = ref<any[]>([])
const loading = ref(true)
const showCreate = ref(false)
const submitting = ref(false)
const formRef = ref()
const roles = ref<any[]>([])
const deptTree = ref<any[]>([])

const form = ref({
  username: '',
  password: '',
  real_name: '',
  user_type: 'STUDENT',
  employee_role: '',
  phone: '',
  email: '',
  dept_id: null as number | null,
  role_ids: [] as number[],
})

const rules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 2, max: 50, message: '2-50个字符', trigger: 'blur' },
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, max: 50, message: '6-50个字符', trigger: 'blur' },
  ],
  real_name: [{ required: true, message: '请输入真实姓名', trigger: 'blur' }],
  user_type: [{ required: true, message: '请选择用户类型', trigger: 'change' }],
  employee_role: [
    { required: true, message: '请选择员工角色', trigger: 'change' },
  ],
}

function resetForm() {
  form.value = { username: '', password: '', real_name: '', user_type: 'STUDENT', employee_role: '', phone: '', email: '', dept_id: null, role_ids: [] }
  formRef.value?.resetFields()
}

function userTypeTag(type: string) {
  const map: Record<string, string> = { ADMIN: 'danger', EMPLOYEE: 'warning', STUDENT: 'success', VISITOR: 'info' }
  return map[type] || 'info'
}

function userTypeLabel(type: string) {
  const map: Record<string, string> = { ADMIN: '管理员', EMPLOYEE: '员工', STUDENT: '学生', VISITOR: '个人客户' }
  return map[type] || type
}

function maskPhone(phone: string): string {
  if (!phone) return '--'
  if (phone.length >= 11) {
    return phone.slice(0, 3) + '****' + phone.slice(7)
  }
  if (phone.length >= 7) {
    return phone.slice(0, 3) + '***' + phone.slice(6)
  }
  return phone
}

async function handleCreate() {
  await formRef.value.validate()
  submitting.value = true
  try {
    const payload = { ...form.value }
    if (payload.employee_role === '') payload.employee_role = undefined as any
    await request.post('/system/users', payload)
    ElMessage.success('创建成功')
    showCreate.value = false
    const res = await request.get('/system/users', { params: { page: 1, page_size: 20 } })
    users.value = res.data?.list || []
  } catch {
    // handled by interceptor
  } finally {
    submitting.value = false
  }
}

onMounted(async () => {
  const [userRes, roleRes, deptRes] = await Promise.all([
    request.get('/system/users', { params: { page: 1, page_size: 20 } }),
    request.get('/system/roles'),
    request.get('/system/depts/tree'),
  ])
  users.value = userRes.data?.list || []
  roles.value = roleRes.data || []
  deptTree.value = deptRes.data || []
  loading.value = false
})
</script>

<style scoped>
.sys-page .table-card { min-height: 200px; }
</style>
