<template>
  <div>
    <el-card shadow="never" style="margin-bottom: 16px">
      <el-row :gutter="16" align="middle">
        <el-col :span="5">
          <el-select v-model="filters.payment_status" placeholder="缴费状态" clearable @change="loadData" style="width: 100%">
            <el-option label="未缴费" value="未缴费" />
            <el-option label="已缴费" value="已缴费" />
          </el-select>
        </el-col>
        <el-col :span="5">
          <el-select v-model="filters.photo_review_status" placeholder="照片审核状态" clearable @change="loadData" style="width: 100%">
            <el-option label="待审核" value="待审核" />
            <el-option label="已通过" value="已通过" />
            <el-option label="不通过" value="不通过" />
          </el-select>
        </el-col>
        <el-col :span="4">
          <el-button type="primary" @click="loadData">查询</el-button>
          <el-button @click="resetFilters">重置</el-button>
        </el-col>
        <el-col :span="5" style="text-align: right">
          <el-button type="success" @click="openDialog()">新增批次</el-button>
        </el-col>
      </el-row>
    </el-card>

    <el-card shadow="never">
      <el-table :data="tableData" border stripe style="width: 100%" v-loading="loading">
        <el-table-column prop="id" label="ID" width="70" />
        <el-table-column prop="name" label="批次名称" min-width="160" />
        <el-table-column prop="exam_date" label="考试日期" width="130" />
        <el-table-column prop="exam_center" label="考点" width="160" />
        <el-table-column prop="payment_status" label="缴费状态" width="110">
          <template #default="{ row }">
            <el-tag :type="row.payment_status === '已缴费' ? 'success' : 'warning'" size="small">
              {{ row.payment_status }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="photo_review_status" label="照片审核" width="110">
          <template #default="{ row }">
            <el-tag
              :type="row.photo_review_status === '已通过' ? 'success' : row.photo_review_status === '不通过' ? 'danger' : 'info'"
              size="small"
            >
              {{ row.photo_review_status }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" width="180">
          <template #default="{ row }">
            {{ row.created_at ? row.created_at.replace('T', ' ').slice(0, 19) : '-' }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button size="small" @click="openDialog(row)">编辑</el-button>
            <el-popconfirm title="确认删除？" @confirm="handleDelete(row.id)">
              <template #reference>
                <el-button size="small" type="danger">删除</el-button>
              </template>
            </el-popconfirm>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        style="margin-top: 16px; justify-content: flex-end"
        v-model:current-page="pagination.page"
        v-model:page-size="pagination.pageSize"
        :total="pagination.total"
        :page-sizes="[10, 20, 50, 100]"
        layout="total, sizes, prev, pager, next"
        @size-change="loadData"
        @current-change="loadData"
      />
    </el-card>

    <el-dialog v-model="dialogVisible" :title="isEdit ? '编辑批次' : '新增批次'" width="500px" destroy-on-close>
      <el-form :model="form" label-width="100px" :rules="rules" ref="formRef">
        <el-form-item label="批次名称" prop="name">
          <el-input v-model="form.name" placeholder="如：2026年春季高考第一批" />
        </el-form-item>
        <el-form-item label="考试日期" prop="exam_date">
          <el-input v-model="form.exam_date" placeholder="如：2026-06-07" />
        </el-form-item>
        <el-form-item label="考点" prop="exam_center">
          <el-input v-model="form.exam_center" placeholder="如：XX县第一中学" />
        </el-form-item>
        <el-form-item label="缴费状态">
          <el-select v-model="form.payment_status" style="width: 100%">
            <el-option label="未缴费" value="未缴费" />
            <el-option label="已缴费" value="已缴费" />
          </el-select>
        </el-form-item>
        <el-form-item label="照片审核状态">
          <el-select v-model="form.photo_review_status" style="width: 100%">
            <el-option label="待审核" value="待审核" />
            <el-option label="已通过" value="已通过" />
            <el-option label="不通过" value="不通过" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit" :loading="submitting">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import api from '../api'

const loading = ref(false)
const submitting = ref(false)
const tableData = ref([])
const dialogVisible = ref(false)
const isEdit = ref(false)
const formRef = ref(null)

const filters = reactive({ payment_status: '', photo_review_status: '' })
const pagination = reactive({ page: 1, pageSize: 20, total: 0 })
const form = reactive({
  id: null,
  name: '',
  exam_date: '',
  exam_center: '',
  payment_status: '未缴费',
  photo_review_status: '待审核',
})

const rules = {
  name: [{ required: true, message: '请输入批次名称', trigger: 'blur' }],
  exam_date: [{ required: true, message: '请输入考试日期', trigger: 'blur' }],
  exam_center: [{ required: true, message: '请输入考点', trigger: 'blur' }],
}

async function loadData() {
  loading.value = true
  try {
    const { data } = await api.getBatches({
      page: pagination.page,
      page_size: pagination.pageSize,
      payment_status: filters.payment_status || undefined,
      photo_review_status: filters.photo_review_status || undefined,
    })
    tableData.value = data.items
    pagination.total = data.total
  } finally {
    loading.value = false
  }
}

function resetFilters() {
  filters.payment_status = ''
  filters.photo_review_status = ''
  pagination.page = 1
  loadData()
}

function openDialog(row) {
  isEdit.value = !!row
  if (row) {
    Object.assign(form, { ...row })
  } else {
    Object.assign(form, {
      id: null,
      name: '',
      exam_date: '',
      exam_center: '',
      payment_status: '未缴费',
      photo_review_status: '待审核',
    })
  }
  dialogVisible.value = true
}

async function handleSubmit() {
  try {
    await formRef.value.validate()
  } catch {
    return
  }
  submitting.value = true
  try {
    const payload = { ...form }
    delete payload.id
    delete payload.created_at
    delete payload.deleted_at
    if (isEdit.value) {
      await api.updateBatch(form.id, payload)
      ElMessage.success('更新成功')
    } else {
      await api.createBatch(payload)
      ElMessage.success('创建成功')
    }
    dialogVisible.value = false
    loadData()
  } catch (e) {
    ElMessage.error(e.response?.data?.detail || '操作失败')
  } finally {
    submitting.value = false
  }
}

async function handleDelete(id) {
  try {
    await api.deleteBatch(id)
    ElMessage.success('已删除')
    loadData()
  } catch (e) {
    ElMessage.error(e.response?.data?.detail || '删除失败')
  }
}

onMounted(() => {
  loadData()
})
</script>
