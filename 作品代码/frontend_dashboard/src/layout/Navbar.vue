<template>
  <div class="navbar">
    <hamburger id="hamburger-container" :is-active="appStore.sidebar.opened" class="hamburger-container"
      @toggleClick="toggleSideBar" />
    <breadcrumb v-if="!settingsStore.topNav" id="breadcrumb-container" class="breadcrumb-container" />
    <top-nav v-if="settingsStore.topNav" id="topmenu-container" class="topmenu-container" />

    <div class="right-menu">
      <template v-if="appStore.device !== 'mobile'">
        <header-search id="header-search" class="right-menu-item" />

        <screenfull id="screenfull" class="right-menu-item hover-effect" />

        <el-tooltip content="主题模式" effect="dark" placement="bottom">
          <div class="right-menu-item hover-effect theme-switch-wrapper" @click="toggleTheme">
            <svg-icon v-if="settingsStore.isDark" icon-class="sunny" />
            <svg-icon v-if="!settingsStore.isDark" icon-class="moon" />
          </div>
        </el-tooltip>

        <el-tooltip content="布局大小" effect="dark" placement="bottom">
          <size-select id="size-select" class="right-menu-item hover-effect" />
        </el-tooltip>
      </template>

      <el-dropdown trigger="click" class="right-menu-item hover-effect msg-bell" placement="bottom-end">
        <div class="bell-wrapper">
          <el-badge :value="alertBadgeCount" :hidden="alertBadgeCount === 0" class="item">
            <svg-icon icon-class="message" />
          </el-badge>
        </div>
        <template #dropdown>
          <el-dropdown-menu class="msg-dropdown-menu">
            <div class="msg-header">
              <span>未处理的离线告警 (仅本部门)</span>
            </div>
            <el-scrollbar max-height="300px">
              <template v-if="sensorAlerts.length > 0">
                <el-dropdown-item v-for="item in sensorAlerts" :key="`sensor_${item.dataId}`" class="msg-item">
                  <div class="msg-content">
                    <div class="msg-title"><span style="color: #F56C6C; margin-right: 5px;">●</span>{{ item.sensorName }}数据超限</div>
                    <div class="msg-time">{{ item.value }} {{ alarmUnit(item.dataType) }} · {{ item.createTime }}</div>
                    <div class="msg-time" style="color: #E6A23C;">{{ item.alarmMessage }}</div>
                  </div>
                  <el-button type="success" plain size="small" @click.stop="handleSensorRead(item)">标为已读</el-button>
                </el-dropdown-item>
              </template>
              <template v-if="offlineGateways.length > 0">
                <el-dropdown-item v-for="g in offlineGateways" :key="g.gatewayId" class="msg-item">
                  <div class="msg-content">
                    <div class="msg-title">
                      <span style="color: #F56C6C; margin-right: 5px;">●</span>{{ g.gatewayName }}
                    </div>
                    <div class="msg-time">最后上报: {{ g.lastReportTime }}</div>
                  </div>
                  <el-button type="success" plain size="small"
                    style="font-weight: bold; border-width: 2px; padding: 8px 12px;" @click.stop="handleRead(g)">
                    标为已读
                  </el-button>
                </el-dropdown-item>
              </template>
              <div v-if="offlineGateways.length === 0 && sensorAlerts.length === 0" class="msg-empty">
                暂无异常网关
              </div>
            </el-scrollbar>
          </el-dropdown-menu>
        </template>
      </el-dropdown>
      <el-dropdown @command="handleCommand" class="avatar-container right-menu-item hover-effect" trigger="hover">
        <div class="avatar-wrapper">
          <img :src="userStore.avatar" class="user-avatar" />
          <span class="user-nickname"> {{ userStore.nickName }} </span>
        </div>
        <template #dropdown>
          <el-dropdown-menu>
            <template v-if="!isStaticMode">
              <router-link to="/user/profile">
                <el-dropdown-item>个人中心</el-dropdown-item>
              </router-link>
              <el-dropdown-item divided command="logout">
                <span>退出登录</span>
              </el-dropdown-item>
            </template>
            <el-dropdown-item v-else disabled>纯前端演示模式</el-dropdown-item>
          </el-dropdown-menu>
        </template>
      </el-dropdown>

      <div class="right-menu-item hover-effect setting" @click="setLayout" v-if="settingsStore.showSettings">
        <svg-icon icon-class="more-up" />
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onBeforeUnmount } from 'vue'
import { ElMessageBox, ElNotification } from 'element-plus'
import Breadcrumb from '@/components/Breadcrumb'
import TopNav from '@/components/TopNav'
import Hamburger from '@/components/Hamburger'
import Screenfull from '@/components/Screenfull'
import SizeSelect from '@/components/SizeSelect'
import HeaderSearch from '@/components/HeaderSearch'
import useAppStore from '@/store/modules/app'
import useUserStore from '@/store/modules/user'
import useSettingsStore from '@/store/modules/settings'
import { listAllGateway } from "@/api/aulibrain/gateway"
import { listAllData } from "@/api/aulibrain/data"

const appStore = useAppStore()
const userStore = useUserStore()
const settingsStore = useSettingsStore()
const isStaticMode = import.meta.env.VITE_APP_STATIC_MODE === 'true'
const offlineGateways = ref([])
const sensorAlerts = ref([])
const alertBadgeCount = computed(() => offlineGateways.value.length + sensorAlerts.value.length)
let checkTimer = null
const notifiedGatewayKeys = new Set()
const notifiedSensorKeys = new Set()

const alarmUnit = dataType => ({ '8': '℃', '4': 'm³/s', '2': 'mm', '5': '℃', '6': '%RH', '7': 'lx' }[String(dataType)] || '')

const checkSensorDataAlerts = async () => {
  try {
    const res = await listAllData()
    const rows = res?.rows || res?.data || []
    const cutoff = Date.now() - 24 * 60 * 60 * 1000
    const dismissed = JSON.parse(localStorage.getItem('dismissed_sensor_data_alerts') || '{}')
    const latestBySensor = new Map()

    rows.forEach(item => {
      const time = new Date(String(item.createTime).replace(/-/g, '/')).getTime()
      if (!item.alarmStatus || time < cutoff) return
      if (!latestBySensor.has(item.sensorId)) latestBySensor.set(item.sensorId, item)
    })

    const alerts = [...latestBySensor.values()].filter(item => String(dismissed[item.sensorId]) !== String(item.dataId))
    sensorAlerts.value = alerts
    const fresh = alerts.filter(item => {
      const key = `${item.sensorId}_${item.dataId}`
      if (notifiedSensorKeys.has(key)) return false
      notifiedSensorKeys.add(key)
      return true
    })

    if (fresh.length) {
      const summary = fresh.slice(0, 3).map(item => `${item.sensorName} ${item.value}${alarmUnit(item.dataType)}`).join('；')
      ElNotification({
        title: '监测数据超限告警',
        message: `检测到 ${fresh.length} 个传感设备存在超限数据：${summary}${fresh.length > 3 ? '……' : ''}`,
        type: 'warning',
        duration: 10000
      })
    }
  } catch (err) {
    console.error('检查传感数据告警失败', err)
  }
}
const currentDeptId = computed(() => userStore.deptId || userStore.user?.deptId)
const currentUserId = computed(() => userStore.id || userStore.user?.userId || 'default_user')

const checkOfflineGateways = async () => {
  try {
    const res = await listAllGateway()
    if (!res || !res.rows) return

    const now = new Date().getTime()
    const HALF_HOUR = 30 * 60 * 1000
    const storageKey = `dismissed_alerts_${currentUserId.value}`
    const dismissedAlerts = JSON.parse(localStorage.getItem(storageKey) || '{}')
    const alerts = res.rows.filter(item => {
      if (!item.lastReportTime) return false

      const lastTime = new Date(item.lastReportTime).getTime()
      const isOfflineLong = (now - lastTime) > HALF_HOUR
      const isMyDept = String(item.deptId) === String(currentDeptId.value)
      const notDismissed = dismissedAlerts[item.gatewayId] !== item.lastReportTime

      return isOfflineLong && isMyDept && notDismissed
    })

    offlineGateways.value = alerts
    let hasNewAlert = false
    alerts.forEach(g => {
      const uniqueKey = `${g.gatewayId}_${g.lastReportTime}`
      if (!notifiedGatewayKeys.has(uniqueKey)) {
        hasNewAlert = true
        notifiedGatewayKeys.add(uniqueKey)
      }
    })

    if (hasNewAlert && alerts.length > 0) {
      ElNotification({
        title: '设备运行异常',
        message: `检测到您部门有 ${alerts.length} 个网关掉线超过半小时，请点击右上角消息栏查看处理。`,
        type: 'error',
        duration: 8000
      })
    }
  } catch (err) {
    console.error("全局检查网关状态失败", err)
  }
}
const handleRead = (gateway) => {
  const storageKey = `dismissed_alerts_${currentUserId.value}`
  const dismissedAlerts = JSON.parse(localStorage.getItem(storageKey) || '{}')
  dismissedAlerts[gateway.gatewayId] = gateway.lastReportTime
  localStorage.setItem(storageKey, JSON.stringify(dismissedAlerts))
  offlineGateways.value = offlineGateways.value.filter(g => g.gatewayId !== gateway.gatewayId)
}

const handleSensorRead = item => {
  const dismissed = JSON.parse(localStorage.getItem('dismissed_sensor_data_alerts') || '{}')
  dismissed[item.sensorId] = item.dataId
  localStorage.setItem('dismissed_sensor_data_alerts', JSON.stringify(dismissed))
  sensorAlerts.value = sensorAlerts.value.filter(alert => alert.dataId !== item.dataId)
}
onMounted(() => {
  checkOfflineGateways()
  checkSensorDataAlerts()
  checkTimer = setInterval(() => {
    checkOfflineGateways()
    checkSensorDataAlerts()
  }, 5 * 60 * 1000)
})

onBeforeUnmount(() => {
  if (checkTimer) clearInterval(checkTimer)
})


function toggleSideBar() {
  appStore.toggleSideBar()
}

function handleCommand(command) {
  switch (command) {
    case "setLayout":
      setLayout()
      break
    case "logout":
      logout()
      break
    default:
      break
  }
}

function logout() {
  ElMessageBox.confirm('确定注销并退出系统吗？', '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(() => {
    userStore.logOut().then(() => {
      location.href = '/index'
    })
  }).catch(() => { })
}

const emits = defineEmits(['setLayout'])
function setLayout() {
  emits('setLayout')
}

function toggleTheme() {
  settingsStore.toggleTheme()
}
</script>

<style lang='scss' scoped>
.navbar {
  height: 50px;
  overflow: hidden;
  position: relative;
  background: var(--navbar-bg);
  box-shadow: 0 1px 4px rgba(0, 21, 41, 0.08);

  .hamburger-container {
    line-height: 46px;
    height: 100%;
    float: left;
    cursor: pointer;
    transition: background 0.3s;
    -webkit-tap-highlight-color: transparent;

    &:hover {
      background: rgba(0, 0, 0, 0.025);
    }
  }

  .breadcrumb-container {
    float: left;
  }

  .topmenu-container {
    position: absolute;
    left: 50px;
  }

  .errLog-container {
    display: inline-block;
    vertical-align: top;
  }

  .right-menu {
    float: right;
    height: 100%;
    line-height: 50px;
    display: flex;

    &:focus {
      outline: none;
    }

    .right-menu-item {
      display: inline-block;
      padding: 0 8px;
      height: 100%;
      font-size: 18px;
      color: #5a5e66;
      vertical-align: text-bottom;

      &.hover-effect {
        cursor: pointer;
        transition: background 0.3s;

        &:hover {
          background: rgba(0, 0, 0, 0.025);
        }
      }

      &.theme-switch-wrapper {
        display: flex;
        align-items: center;

        svg {
          transition: transform 0.3s;

          &:hover {
            transform: scale(1.15);
          }
        }
      }
    }

    
    
    .msg-bell {
      display: flex;
      align-items: center;
      margin-right: 20px;

      
      .bell-wrapper {
        position: relative;
        margin-top: 5px;

        .item :deep(.el-badge__content) {
          top: 10px;
          right: 5px;
        }
      }
    }

    .avatar-container {
      margin-right: 0px;
      padding-right: 0px;

      .avatar-wrapper {
        margin-top: 10px;
        right: 5px;
        position: relative;

        .user-avatar {
          cursor: pointer;
          width: 30px;
          height: 30px;
          border-radius: 50%;
        }

        .user-nickname {
          position: relative;
          left: 5px;
          bottom: 10px;
          font-size: 14px;
          font-weight: bold;
        }

        i {
          cursor: pointer;
          position: absolute;
          right: -20px;
          top: 25px;
          font-size: 12px;
        }
      }
    }
  }
}
</style>

<style lang="scss">
.msg-dropdown-menu {
  width: 320px;
  padding: 0;

  .msg-header {
    padding: 12px 16px;
    border-bottom: 1px solid #ebeef5;
    font-size: 14px;
    font-weight: bold;
    color: #606266;
    background-color: #f8f9fa;
  }

  .msg-item {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 12px 16px;
    border-bottom: 1px solid #f0f0f0;
    cursor: default;
    

    &:hover {
      background-color: #fafafa;
    }

    .msg-content {
      display: flex;
      flex-direction: column;
      gap: 6px;

      .msg-title {
        font-size: 14px;
        font-weight: 500;
        color: #303133;
      }

      .msg-time {
        font-size: 12px;
        color: #909399;
      }
    }
  }

  .msg-empty {
    padding: 30px 0;
    text-align: center;
    color: #909399;
    font-size: 13px;
  }
}
</style>
