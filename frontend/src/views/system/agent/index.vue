<template>
  <div class="sys-page">
    <div class="page-toolbar">
      <h2 class="page-title">Agent管理</h2>
      <el-button type="primary" :icon="Plus" @click="openCreate">新增Agent</el-button>
    </div>

    <div class="table-card">
      <SkeletonTable v-if="loading" :rows="5" :columns="['70px','150px','180px','200px','70px','80px']" :showActions="true" />
      <el-table v-else :data="agents" style="width: 100%" empty-text="暂无数据">
        <el-table-column label="图标" width="70">
          <template #default="{ row }"><span style="font-size:24px">{{ row.icon }}</span></template>
        </el-table-column>
        <el-table-column prop="agent_id" label="标识" width="150" />
        <el-table-column prop="name" label="名称" width="180" />
        <el-table-column prop="description" label="描述" min-width="200" show-overflow-tooltip />
        <el-table-column prop="sort" label="排序" width="70" />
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

    <el-dialog v-model="showDialog" :title="isEdit ? '编辑Agent' : '新增Agent'" width="700px" class="theme-dialog">
      <el-form :model="form" label-width="100px">
        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="标识" required>
              <el-input v-model="form.agent_id" :disabled="isEdit" placeholder="唯一标识，如 my_agent" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="名称" required>
              <el-input v-model="form.name" placeholder="Agent名称" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="16">
          <el-col :span="8">
            <el-form-item label="图标">
              <el-input v-model="form.icon" placeholder="如 🤖" maxlength="10" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="渐变色">
              <el-input v-model="form.gradient" placeholder="#1E40AF,#D97706" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="排序">
              <el-input-number v-model="form.sort" :min="0" style="width:100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="描述">
          <el-input v-model="form.description" placeholder="简短描述" />
        </el-form-item>
        <el-form-item label="欢迎语">
          <el-input v-model="form.welcome_message" type="textarea" :rows="2" placeholder="新对话时的欢迎消息" />
        </el-form-item>
        <el-form-item label="系统提示词">
          <el-input v-model="form.system_prompt" type="textarea" :rows="6" placeholder="Agent系统提示词" />
        </el-form-item>
        <el-form-item label="知识库分类">
          <el-select v-model="form.allowed_categories" multiple style="width:100%">
            <el-option label="公司信息" value="公司信息" />
            <el-option label="公司业务" value="公司业务" />
            <el-option label="留学指南" value="留学指南" />
            <el-option label="课程项目" value="课程项目" />
            <el-option label="活动讲座" value="活动讲座" />
            <el-option label="用户合规管理" value="用户合规管理" />
            <el-option label="项目文档" value="项目文档" />
            <el-option label="测试资料" value="测试资料" />
          </el-select>
        </el-form-item>
        <el-form-item label="状态">
          <el-radio-group v-model="form.status">
            <el-radio value="正常">正常</el-radio>
            <el-radio value="停用">停用</el-radio>
          </el-radio-group>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showDialog = false">取消</el-button>
        <el-button type="primary" @click="handleSave">{{ isEdit ? '保存' : '创建' }}</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import request from '@/api/request'
import SkeletonTable from '@/components/SkeletonTable.vue'

const agents = ref<any[]>([])
const loading = ref(true)
const showDialog = ref(false)
const isEdit = ref(false)
const form = ref<any>({
  agent_id: '', name: '', icon: '🤖', gradient: '#1E40AF,#D97706',
  welcome_message: '', description: '', system_prompt: '',
  allowed_categories: [], status: '正常', sort: 0,
})

async function fetchData() {
  const res = await request.get('/agents/all')
  agents.value = res.data
}

function openCreate() {
  isEdit.value = false
  form.value = { agent_id: '', name: '', icon: '🤖', gradient: '#1E40AF,#D97706', welcome_message: '', description: '', system_prompt: '', allowed_categories: [], status: '正常', sort: 0 }
  showDialog.value = true
}

function openEdit(row: any) {
  isEdit.value = true
  form.value = { ...row }
  showDialog.value = true
}

async function handleSave() {
  if (isEdit.value) {
    await request.put(`/agents/${form.value.agent_id}`, form.value)
    ElMessage.success('更新成功')
  } else {
    await request.post('/agents', form.value)
    ElMessage.success('创建成功')
  }
  showDialog.value = false
  fetchData()
}

async function handleDelete(row: any) {
  try {
    await ElMessageBox.confirm(`确定删除Agent「${row.name}」吗？`, '提示')
    await request.delete(`/agents/${row.agent_id}`)
    ElMessage.success('删除成功')
    fetchData()
  } catch {}
}

onMounted(async () => {
  loading.value = true
  await fetchData()
  loading.value = false
})
</script>

<style scoped>
.sys-page .table-card { min-height: 200px; }
</style>
