<template>
  <div class="app-container">
    <el-card shadow="never">
      <template #header>
        <div class="header-row">
          <div>
            <h2>弱网缓存与补发</h2>
            <p>展示网关离线期间写入影子存储的待补发记录</p>
          </div>
          <el-button type="primary" :loading="resending" :disabled="pendingCount === 0" @click="startResend">
            开始补发
          </el-button>
        </div>
      </template>

      <el-progress :percentage="progress" :stroke-width="10" />

      <el-table v-loading="loading" :data="records" style="margin-top: 20px">
        <el-table-column prop="sequence" label="缓存序号" width="130" />
        <el-table-column prop="collectedAt" label="原始采集时间" min-width="170" />
        <el-table-column prop="sensorName" label="传感设备" min-width="140" />
        <el-table-column label="监测数据" min-width="140">
          <template #default="scope">{{ scope.row.value }} {{ scope.row.unit }}</template>
        </el-table-column>
        <el-table-column prop="retryCount" label="重试次数" width="100" align="center" />
        <el-table-column label="补发状态" width="120">
          <template #default="scope">
            <el-tag :type="statusType(scope.row.status)">{{ statusText(scope.row.status) }}</el-tag>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { computed, onMounted, onBeforeUnmount, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { getWeakNetworkRecords, getWeakNetworkStatus, startWeakNetworkResend } from '@/api/weakNetwork'

const props = defineProps({ gatewayId: { type: [Number, String], required: true } })
const records = ref([])
const loading = ref(false)
const resending = ref(false)
let timer

const pendingCount = computed(() => records.value.filter(item => item.status !== 'success').length)
const progress = computed(() => records.value.length
  ? Math.round((records.value.length - pendingCount.value) / records.value.length * 100)
  : 0)

const statusText = status => ({ pending: '待补发', sending: '补发中', success: '已确认', failed: '等待重试' }[status] || '未知')
const statusType = status => ({ pending: 'info', sending: 'primary', success: 'success', failed: 'warning' }[status] || 'info')

async function loadRecords() {
  loading.value = true
  try {
    const response = await getWeakNetworkRecords({ gatewayId: props.gatewayId })
    records.value = response.rows || response.data || []
  } finally {
    loading.value = false
  }
}

async function refreshStatus() {
  const response = await getWeakNetworkStatus(props.gatewayId)
  if (response.data?.records) records.value = response.data.records
  if (response.data?.completed) {
    resending.value = false
    clearInterval(timer)
    ElMessage.success('历史缓存数据补发完成')
  }
}

async function startResend() {
  resending.value = true
  try {
    await startWeakNetworkResend(props.gatewayId)
    timer = window.setInterval(refreshStatus, 1500)
  } catch (error) {
    resending.value = false
    throw error
  }
}

onMounted(loadRecords)
onBeforeUnmount(() => clearInterval(timer))
</script>

<style scoped>
.header-row{display:flex;align-items:center;justify-content:space-between}.header-row h2{margin:0 0 6px;font-size:18px}.header-row p{margin:0;color:#909399;font-size:12px}
</style>
