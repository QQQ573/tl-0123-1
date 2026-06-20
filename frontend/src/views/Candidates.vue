<template>
  <div>
    <el-card shadow="never" style="margin-bottom: 16px">
      <el-row :gutter="16" align="middle">
        <el-col :span="5">
          <el-input v-model="filters.keyword" placeholder="搜索考生号/姓名" clearable @clear="loadData" @keyup.enter="loadData" />
        </el-col>
        <el-col :span="5">
          <el-select v-model="filters.batch_id" placeholder="筛选批次" clearable @change="loadData" style="width: 100%">
            <el-option v-for="b in batchOptions" :key="b.id" :label="b.name" :value="b.id" />
          </el-select>
        </el-col>
        <el-col :span="5">
          <el-select v-model="filters.subject_combo" placeholder="筛选选科组合" clearable @change="loadData" style="width: 100%">
            <el-option v-for="c in combos" :key="c" :label="c" :value="c" />
          </el-select>
        </el-col>
        <el-col :span="4">
          <el-button type="primary" @click="loadData">查询</el-button>
          <el-button @click="resetFilters">重置</el-button>
        </el-col>
        <el-col :span="5" style="text-align: right">
          <el-button type="success" @click="openDialog()">新增考生</el-button>
        </el-col>
      </el-row>
    </el-card>

    <el-card shadow="never">
      <el-table :data="tableData" border stripe style="width: 100%" v-loading="loading">
        <el-table-column prop="id" label="ID" width="70" />
        <el-table-column prop="exam_number" label="考生号" width="160" />
        <el-table-column prop="name" label="姓名" width="100" />
        <el-table-column prop="subject_combo" label="选科组合" min-width="200" />
        <el-table-column prop="residency" label="户籍属性" width="120" />
        <el-table-column label="证件照" width="90" align="center">
          <template #default="{ row }">
            <el-image
              v-if="row.photo_filename"
              :src="`/uploads/${row.photo_filename}`"
              style="width: 50px; height: 50px; border-radius: 4px"
              fit="cover"
              :preview-src-list="[`/uploads/${row.photo_filename}`]"
            />
            <span v-else style="color: #999; font-size: 12px">未上传</span>
          </template>
        </el-table-column>
        <el-table-column label="批次" width="100">
          <template #default="{ row }">
            {{ getBatchName(row.batch_id) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="220" fixed="right">
          <template #default="{ row }">
            <el-button size="small" @click="openDialog(row)">编辑</el-button>
            <el-button size="small" type="warning" @click="openPhotoDialog(row)">照片</el-button>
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

    <el-dialog v-model="dialogVisible" :title="isEdit ? '编辑考生' : '新增考生'" width="500px" destroy-on-close>
      <el-form :model="form" label-width="90px" :rules="rules" ref="formRef">
        <el-form-item label="考生号" prop="exam_number">
          <el-input v-model="form.exam_number" :disabled="isEdit" placeholder="请输入考生号" />
        </el-form-item>
        <el-form-item label="姓名" prop="name">
          <el-input v-model="form.name" placeholder="请输入姓名" />
        </el-form-item>
        <el-form-item label="选科组合" prop="subject_combo">
          <el-select v-model="form.subject_combo" placeholder="请选择选科组合" style="width: 100%">
            <el-option v-for="c in combos" :key="c" :label="c" :value="c" />
          </el-select>
        </el-form-item>
        <el-form-item label="户籍属性" prop="residency">
          <el-select v-model="form.residency" placeholder="请选择户籍属性" style="width: 100%">
            <el-option label="城镇" value="城镇" />
            <el-option label="农村" value="农村" />
          </el-select>
        </el-form-item>
        <el-form-item label="报名批次">
          <el-select v-model="form.batch_id" placeholder="请选择批次" clearable style="width: 100%">
            <el-option v-for="b in batchOptions" :key="b.id" :label="b.name" :value="b.id" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit" :loading="submitting">确定</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="photoDialogVisible" title="上传证件照" width="450px" destroy-on-close>
      <div v-if="photoCandidate" style="margin-bottom: 12px">
        <span>考生：{{ photoCandidate.name }}（{{ photoCandidate.exam_number }}）</span>
      </div>
      <el-upload
        ref="uploadRef"
        :auto-upload="false"
        :limit="1"
        accept=".jpg,.jpeg,.png"
        :on-change="onPhotoChange"
        drag
      >
        <el-icon style="font-size: 48px; color: #c0c4cc"><upload-filled /></el-icon>
        <div style="margin-top: 8px">拖拽或点击上传 JPG/PNG</div>
        <template #tip>
          <div style="color: #909399; font-size: 12px; margin-top: 8px">
            要求：分辨率 ≥ 413×626，文件 ≤ 200KB，白色背景
          </div>
        </template>
      </el-upload>
      <template #footer>
        <el-button @click="photoDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handlePhotoUpload" :loading="uploading" :disabled="!photoFile">
          上传
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { UploadFilled } from '@element-plus/icons-vue'
import api from '../api'

const loading = ref(false)
const submitting = ref(false)
const uploading = ref(false)
const tableData = ref([])
const combos = ref([])
const batchOptions = ref([])
const dialogVisible = ref(false)
const photoDialogVisible = ref(false)
const isEdit = ref(false)
const formRef = ref(null)
const uploadRef = ref(null)
const photoCandidate = ref(null)
const photoFile = ref(null)

const filters = reactive({ keyword: '', batch_id: null, subject_combo: '' })
const pagination = reactive({ page: 1, pageSize: 20, total: 0 })
const form = reactive({
  id: null,
  exam_number: '',
  name: '',
  subject_combo: '',
  residency: '',
  batch_id: null,
})

const rules = {
  exam_number: [{ required: true, message: '请输入考生号', trigger: 'blur' }],
  name: [{ required: true, message: '请输入姓名', trigger: 'blur' }],
  subject_combo: [{ required: true, message: '请选择选科组合', trigger: 'change' }],
  residency: [{ required: true, message: '请选择户籍属性', trigger: 'change' }],
}

function getBatchName(batchId) {
  if (!batchId) return '-'
  const b = batchOptions.value.find((x) => x.id === batchId)
  return b ? b.name : batchId
}

async function loadData() {
  loading.value = true
  try {
    const { data } = await api.getCandidates({
      page: pagination.page,
      page_size: pagination.pageSize,
      keyword: filters.keyword || undefined,
      batch_id: filters.batch_id || undefined,
      subject_combo: filters.subject_combo || undefined,
    })
    tableData.value = data.items
    pagination.total = data.total
  } finally {
    loading.value = false
  }
}

async function loadCombos() {
  const { data } = await api.getCombos()
  combos.value = data
}

async function loadBatches() {
  const { data } = await api.getBatches({ page: 1, page_size: 200 })
  batchOptions.value = data.items
}

function resetFilters() {
  filters.keyword = ''
  filters.batch_id = null
  filters.subject_combo = ''
  pagination.page = 1
  loadData()
}

function openDialog(row) {
  isEdit.value = !!row
  if (row) {
    Object.assign(form, { ...row })
  } else {
    Object.assign(form, { id: null, exam_number: '', name: '', subject_combo: '', residency: '', batch_id: null })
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
    if (isEdit.value) {
      await api.updateCandidate(form.id, payload)
      ElMessage.success('更新成功')
    } else {
      await api.createCandidate(payload)
      ElMessage.success('创建成功')
    }
    dialogVisible.value = false
    loadData()
  } catch (e) {
    const msg = e.response?.data?.detail || '操作失败'
    if (Array.isArray(msg)) {
      ElMessage.error(msg.map((m) => m.msg).join('; '))
    } else {
      ElMessage.error(msg)
    }
  } finally {
    submitting.value = false
  }
}

async function handleDelete(id) {
  try {
    await api.deleteCandidate(id)
    ElMessage.success('已删除')
    loadData()
  } catch (e) {
    ElMessage.error(e.response?.data?.detail || '删除失败')
  }
}

function openPhotoDialog(row) {
  photoCandidate.value = row
  photoFile.value = null
  photoDialogVisible.value = true
}

function onPhotoChange(file) {
  photoFile.value = file.raw
}

async function handlePhotoUpload() {
  if (!photoFile.value) return
  uploading.value = true
  try {
    await api.uploadPhoto(photoCandidate.value.id, photoFile.value)
    ElMessage.success('上传成功')
    photoDialogVisible.value = false
    loadData()
  } catch (e) {
    ElMessage.error(e.response?.data?.detail || '上传失败')
  } finally {
    uploading.value = false
  }
}

onMounted(() => {
  loadCombos()
  loadBatches()
  loadData()
})
</script>
