<script setup>
import { ref, computed, watch, onMounted, onUnmounted, nextTick } from 'vue';
import { listAllStation } from "@/api/aulibrain/station";
import { listAllGateway } from "@/api/aulibrain/gateway";
import { listSensorByGatewayId } from "@/api/aulibrain/sensor";
import { listLatestDataBatch } from "@/api/aulibrain/data";
import { getDicts } from "@/api/system/dict/data";
import { formatSensorValue } from "@/utils/sensor";
import { getLatestGatewayStatus } from "@/api/aulibrain/data";
const gwVoltage = ref('--');
const gwSignal = ref('--');
let timer = null;
let dataTimer = null;
let animationFrameId = null;
const sensorBoxRef = ref(null);
const dataBoxRef = ref(null);
const isSensorHover = ref(false);
const isDataHover = ref(false);
const isLoading = ref(false);
const scrollState = {
  sensor: { scrollTop: 0, direction: 1, step: 0.2, isPaused: false },
  data: { scrollTop: 0, direction: 1, step: 0.2, isPaused: false }
};

onMounted(() => {
  document.body.setAttribute('style-backup', document.body.style.overflow);
  document.body.style.overflow = 'hidden';

  loadDictData();
  loadHiddenSettings();
  
  initDataChain();

  updateTime();
  timer = setInterval(updateTime, 1000);

  dataTimer = setInterval(() => {
    refreshDataOnly();
  }, 15000);

  startAutoScroll();
});

onUnmounted(() => {
  document.body.style.overflow = '';
  if (timer) clearInterval(timer);
  if (dataTimer) clearInterval(dataTimer);
  if (animationFrameId) cancelAnimationFrame(animationFrameId);
});
function startAutoScroll() {
  const animate = () => {
    handleScroll(sensorBoxRef.value, 'sensor', isSensorHover.value);
    handleScroll(dataBoxRef.value, 'data', isDataHover.value);
    animationFrameId = requestAnimationFrame(animate);
  };
  animationFrameId = requestAnimationFrame(animate);
}

function handleScroll(el, key, isHovering) {
  if (!el) return;
  if (el.scrollHeight <= el.clientHeight) return;
  const state = scrollState[key];
  if (state.isPaused) return;
  if (isHovering) { state.scrollTop = el.scrollTop; return; }

  state.scrollTop += state.step * state.direction;
  el.scrollTop = state.scrollTop;

  if (state.direction === 1) {
    if (el.scrollTop + el.clientHeight >= el.scrollHeight - 1) {
      state.isPaused = true;
      state.scrollTop = el.scrollHeight - el.clientHeight;
      el.scrollTop = state.scrollTop;
      state.direction = -1;
      setTimeout(() => { state.isPaused = false; }, 3000);
    }
  } else {
    if (el.scrollTop <= 0) {
      state.isPaused = true;
      state.scrollTop = 0;
      el.scrollTop = 0;
      state.direction = 1;
      setTimeout(() => { state.isPaused = false; }, 5000);
    }
  }
}
const stationList = ref([]);
const gatewayList = ref([]);
const sensorList = ref([]);
const dictDataTypes = ref([]);
const dictDataUnits = ref([]);
const dateStr = ref('');
const timeStr = ref('');
const hiddenSensorIds = ref(new Set());
const hiddenDataKeys = ref(new Set());

function loadHiddenSettings() {
  try {
    const savedSensors = localStorage.getItem('bigscreen_hidden_sensors');
    if (savedSensors) hiddenSensorIds.value = new Set(JSON.parse(savedSensors));
    
    const savedData = localStorage.getItem('bigscreen_hidden_data');
    if (savedData) hiddenDataKeys.value = new Set(JSON.parse(savedData));
  } catch (e) {
    console.error("加载屏蔽设置失败", e);
  }
}

function toggleSensorVisibility(sensorId) {
  if (hiddenSensorIds.value.has(sensorId)) {
    hiddenSensorIds.value.delete(sensorId);
  } else {
    hiddenSensorIds.value.add(sensorId);
  }
  localStorage.setItem('bigscreen_hidden_sensors', JSON.stringify([...hiddenSensorIds.value]));
}

function toggleDataVisibility(sensorId, dataType) {
  const key = `${sensorId}_${dataType}`;
  if (hiddenDataKeys.value.has(key)) {
    hiddenDataKeys.value.delete(key);
  } else {
    hiddenDataKeys.value.add(key);
  }
  localStorage.setItem('bigscreen_hidden_data', JSON.stringify([...hiddenDataKeys.value]));
}
const selectedStationId = ref('');
const selectedGatewayId = ref('');
const showModal = ref(false);
const activeModalType = ref('');
const stationOptions = computed(() => stationList.value);
const gatewayOptions = computed(() => gatewayList.value);
const currentStation = computed(() => stationList.value.find(s => s.stationId === selectedStationId.value));
const currentGateway = computed(() => gatewayList.value.find(g => g.gatewayId === selectedGatewayId.value));
const currentSensors = computed(() => sensorList.value);

const visibleSensors = computed(() => {
  const sensors = sensorList.value.filter(s => !hiddenSensorIds.value.has(s.sensorId));
  return sensors.map(s => ({
    ...s,
    dataList: s.dataList.filter(d => !hiddenDataKeys.value.has(`${s.sensorId}_${d.dataType}`))
  }));
});

const currentGatewayStatus = computed(() => {
  if (!currentGateway.value) return { isOnline: false, text: '未知', class: 'text-gray' };
  return checkOnlineStatus(currentGateway.value);
});

const isLongOffline = computed(() => {
  if (!currentGateway.value || !currentGateway.value.lastReportTime) return false;
  const safeTimeStr = currentGateway.value.lastReportTime.replace(/-/g, '/');
  const lastTime = new Date(safeTimeStr).getTime();
  const now = new Date().getTime();
  const diffHours = (now - lastTime) / (1000 * 60 * 60);
  return diffHours > 1; 
});

function checkOnlineStatus(gateway) {
  if (!gateway || !gateway.lastReportTime) {
    return { isOnline: false, text: '离线', class: 'text-red' };
  }
  const lastReport = new Date(gateway.lastReportTime).getTime();
  const now = new Date().getTime();
  let cycleMin = parseInt(gateway.gatewayPeriod);
  if (isNaN(cycleMin) || cycleMin <= 0) cycleMin = 5;
  const bufferMin = 2;  
  const timeoutThreshold = (cycleMin + bufferMin) * 60 * 1000;
  const isOnline = (now - lastReport) <= timeoutThreshold;
  return isOnline 
    ? { isOnline: true, text: '在线', class: 'text-green' }
    : { isOnline: false, text: '离线', class: 'text-red' };
}

function updateTime() {
  const now = new Date();
  const year = now.getFullYear();
  const month = String(now.getMonth() + 1).padStart(2, '0');
  const day = String(now.getDate()).padStart(2, '0');
  const hours = String(now.getHours()).padStart(2, '0');
  const minutes = String(now.getMinutes()).padStart(2, '0');
  const seconds = String(now.getSeconds()).padStart(2, '0');
  const weekArr = ['星期日', '星期一', '星期二', '星期三', '星期四', '星期五', '星期六'];
  const week = weekArr[now.getDay()];
  dateStr.value = `${year}年${month}月${day}日`;
  timeStr.value = `${week}  ${hours}:${minutes}:${seconds}`;
}

async function loadDictData() {
  try {
    const [typeRes, unitRes] = await Promise.all([
      getDicts("al_sensor_datatype"),
      getDicts("al_sensor_unit")
    ]);
    
    dictDataTypes.value = typeRes.data || [];
    dictDataUnits.value = unitRes.data || [];
    
  } catch (e) { console.error("字典或配置加载失败", e); }
}

function getDictLabel(datas, value) {
  if (!datas || datas.length === 0) return value;
  const action = datas.find(item => item.dictValue == ('' + value));
  return action ? action.dictLabel : value;
}

async function initDataChain() {
  isLoading.value = true;
  try {
    await updateStations();
    if (selectedStationId.value) {
      await updateGateways(selectedStationId.value);
    }
    if (selectedGatewayId.value) {
      await fetchSensorsAndData(selectedGatewayId.value, false);
    }
  } catch (err) {
    console.error("初始化数据失败", err);
  } finally {
    isLoading.value = false;
  }
}

async function updateStations() {
  try {
    const res = await listAllStation();
    const newRows = res.rows || [];
    stationList.value = newRows;
    if (newRows.length > 0 && !selectedStationId.value) {
      selectedStationId.value = newRows[0].stationId;
    }
  } catch (error) { console.error("更新站点失败", error); }
}

async function updateGateways(stationId) {
  try {
    const res = await listAllGateway({ stationId: stationId });
    const newRows = res.rows || [];
    gatewayList.value = newRows;
    const currentExists = newRows.find(g => g.gatewayId === selectedGatewayId.value);
    if (!currentExists && newRows.length > 0) {
      selectedGatewayId.value = newRows[0].gatewayId;
    } else if (newRows.length === 0) {
      selectedGatewayId.value = '';
      sensorList.value = [];
    }
  } catch (error) { console.error("更新网关失败", error); }
}

watch(selectedStationId, async (newVal, oldVal) => {
  if (newVal === oldVal || !newVal) return;
  isLoading.value = true;
  try {
    await updateGateways(newVal);
    if (selectedGatewayId.value) {
      await fetchSensorsAndData(selectedGatewayId.value, false);
    }
  } finally {
    isLoading.value = false;
  }
});

watch(selectedGatewayId, async (newVal, oldVal) => {
  if (newVal === oldVal) return;
  if (!newVal) {
    sensorList.value = [];
    return;
  }
  await fetchSensorsAndData(newVal, true);
});

watch(sensorList, async () => { await nextTick(); }, { deep: true });

async function fetchSensorsAndData(gatewayId, showLoading = false) {
  if (showLoading) isLoading.value = true;
  
  try {
    const [sensorRes, dataRes, statusRes] = await Promise.all([
      listSensorByGatewayId(gatewayId),
      listLatestDataBatch(gatewayId),
      getLatestGatewayStatus(gatewayId) 
    ]);

    let rawSensors = sensorRes.rows || sensorRes.data || (Array.isArray(sensorRes) ? sensorRes : []);
    const allDataList = dataRes.data || dataRes.rows || []; 
    const statusList = statusRes.data || statusRes.rows || []; 
    processSensorData(rawSensors, allDataList, statusList);

  } catch (error) {
    console.error("获取传感器及数据失败", error);
  } finally {
    if (showLoading) {
      setTimeout(() => { isLoading.value = false; }, 300); 
    }
  }
}

async function refreshDataOnly() {
  if (!selectedGatewayId.value) return;
  try {
    const [dataRes, statusRes] = await Promise.all([
      listLatestDataBatch(selectedGatewayId.value),
      getLatestGatewayStatus(selectedGatewayId.value)
    ]);
    
    const allDataList = dataRes.data || dataRes.rows || [];
    const statusList = statusRes.data || statusRes.rows || [];

    processSensorData(sensorList.value, allDataList, statusList);
  } catch (error) {
    console.warn("数据静默刷新失败", error);
  }
}
function processSensorData(sensors, allDataList, statusList = []) {
  if (isLongOffline.value) {
    allDataList = [];
    statusList = [];
  }
  const voltageData = statusList.find(d => String(d.dataType) === '50');
  const signalData = statusList.find(d => String(d.dataType) === '3');

  gwVoltage.value = voltageData && voltageData.value != null ? formatSensorValue(voltageData.value, '50') : '--';
  gwSignal.value = signalData && signalData.value != null ? formatSensorValue(signalData.value, '3') : '--';
  
  sensorList.value = sensors.map(sensor => {
    const myData = allDataList.filter(d => d.sensorId != null && String(d.sensorId) === String(sensor.sensorId));
    
    const distinctDataMap = new Map();
    myData.forEach(d => {
      if (!d.dataType) return;
      if (!distinctDataMap.has(d.dataType)) {
        distinctDataMap.set(d.dataType, {
          dataType: d.dataType,
          label: getDictLabel(dictDataTypes.value, d.dataType),
          value: formatSensorValue(d.value, d.dataType),
          unit: getDictLabel(dictDataUnits.value, d.dataUnit),
          status: d.alarmSmsSent
        });
      }
    });
    
    return {
      ...sensor,
      dataList: Array.from(distinctDataMap.values()).sort((a, b) => {
         return String(a.dataType).localeCompare(String(b.dataType));
      })
    };
  });
}

const openModal = (type) => { activeModalType.value = type; showModal.value = true; };
const closeModal = () => { showModal.value = false; };
</script>

<template>
  <div class="screen-layout-container">

    <div class="header-date">
      <div class="date-row">{{ dateStr }}</div>
      <div class="time-row">{{ timeStr }}</div>
    </div>

    <div class="top-control-wrapper">
      <div class="top-control-bar">
        <div class="mini-select-group">
          <span class="mini-label">站点</span>
          <div class="mini-select-wrapper">
            <select v-model="selectedStationId">
              <option v-for="s in stationOptions" :key="s.stationId" :value="s.stationId">{{ s.stationName }}</option>
            </select>
            <span class="mini-arrow">▼</span>
          </div>
        </div>
        <div class="mini-divider"></div>
        <div class="mini-select-group">
          <span class="mini-label">网关</span>
          <div class="mini-select-wrapper">
            <select v-model="selectedGatewayId" :disabled="gatewayOptions.length === 0">
              <option v-for="g in gatewayOptions" :key="g.gatewayId" :value="g.gatewayId">{{ g.gatewayName }}</option>
            </select>
            <span class="mini-arrow">▼</span>
          </div>
        </div>
      </div>
    </div>

    <div class="side-panel left-panel">
      <div class="glass-panel auto-height station-panel">
        <div class="expand-btn" @click="openModal('stationInfo')" title="查看详情">
          <svg viewBox="0 0 24 24" width="100%" height="100%" stroke="currentColor" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round"><path d="M15 3h6v6M9 21H3v-6M21 3l-7 7M3 21l7-7" /></svg>
        </div>
        <div class="corner top-left"></div><div class="corner top-right"></div><div class="corner bottom-left"></div><div class="corner bottom-right"></div>
        <div v-if="currentStation" class="info-section">
          <div class="panel-header"><div class="ph-content"><span class="ph-title">监测站点</span><span class="ph-en">HYDRO STATION</span></div></div>
          <div class="tech-separator"></div>
          <div class="station-visual-box">
            <div class="visual-row">
              <div class="icon-wrapper name-icon"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z" /><polyline points="9 22 9 12 15 12 15 22" /></svg></div>
              <div class="text-wrapper"><span class="v-label">站点名称 / Name</span><span class="v-value text-scroll text-highlight">{{ currentStation.stationName }}</span></div>
            </div>
          </div>
        </div>
      </div>

      <div class="glass-panel auto-height gateway-panel">
        <div class="expand-btn" @click="openModal('gatewayInfo')" title="查看详情">
          <svg viewBox="0 0 24 24" width="100%" height="100%" stroke="currentColor" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round"><path d="M15 3h6v6M9 21H3v-6M21 3l-7 7M3 21l7-7" /></svg>
        </div>
        <div class="corner top-left"></div><div class="corner top-right"></div><div class="corner bottom-left"></div><div class="corner bottom-right"></div>
        <div v-if="currentGateway" class="info-section">
          <div class="panel-header cyan-theme"><div class="ph-content"><span class="ph-title">网关信息</span><span class="ph-en">EDGE GATEWAY</span></div></div>
          <div class="tech-separator cyan-sep"></div>
          <div class="gateway-visual-box">
            <div class="gw-grid">
              <div class="gw-card"><div class="gw-icon"><svg viewBox="0 0 24 24" stroke="currentColor" fill="none" stroke-width="2"><rect x="2" y="2" width="20" height="8" rx="2" ry="2" /><rect x="2" y="14" width="20" height="8" rx="2" ry="2" /><line x1="6" y1="6" x2="6.01" y2="6" /><line x1="6" y1="18" x2="6.01" y2="18" /></svg></div><div class="gw-info"><span class="gw-label">网关名称</span><span class="gw-val text-scroll text-cyan">{{ currentGateway.gatewayName }}</span></div></div>
              <div class="gw-card"><div class="gw-icon"><svg viewBox="0 0 24 24" stroke="currentColor" fill="none" stroke-width="2"><path d="M18.36 6.64a9 9 0 1 1-12.73 0" /><line x1="12" y1="2" x2="12" y2="12" /></svg></div><div class="gw-info"><span class="gw-label">在线状态</span><span class="gw-val" :class="currentGatewayStatus.class">{{ currentGatewayStatus.text }}</span></div></div>
              <div class="gw-card"><div class="gw-icon"><svg viewBox="0 0 24 24" stroke="currentColor" fill="none" stroke-width="2"><circle cx="12" cy="12" r="10" /><polyline points="12 6 12 12 16 14" /></svg></div><div class="gw-info"><span class="gw-label">上报周期</span><span class="gw-val font-mono">{{ currentGateway.gatewayPeriod || '-' }} min</span></div></div>
              <div class="gw-card"><div class="gw-icon"><svg viewBox="0 0 24 24" stroke="currentColor" fill="none" stroke-width="2"><polyline points="22 12 18 12 15 21 9 3 6 12 2 12" /></svg></div><div class="gw-info"><span class="gw-label">运行模式</span><span class="gw-val">采集</span></div></div>
            </div>
            <div class="gw-status-bar"><span class="bar-label"><svg class="w-icon" viewBox="0 0 24 24" stroke="currentColor" fill="none" stroke-width="2"><circle cx="12" cy="12" r="10" /><polyline points="12 6 12 12 16 14" /></svg>上次上报</span><span class="bar-val font-mono">{{ currentGateway.lastReportTime }}</span><div class="status-dot" :style="{ background: currentGatewayStatus.isOnline ? '#22c55e' : '#ef4444' }"></div></div>
          </div>
        </div>
      </div>

      <div class="glass-panel flex-fill sensor-panel">
        <div class="expand-btn" @click="openModal('list')" title="配置显示">
          <svg viewBox="0 0 24 24" width="100%" height="100%" stroke="currentColor" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round"><path d="M15 3h6v6M9 21H3v-6M21 3l-7 7M3 21l7-7" /></svg>
        </div>
        <div class="corner top-left"></div><div class="corner top-right"></div><div class="corner bottom-left"></div><div class="corner bottom-right"></div>
        <div class="panel-header blue-theme"><div class="ph-content"><span class="ph-title">传感设备信息</span><span class="ph-en">SENSING NODES</span></div></div>
        <div class="tech-separator blue-sep"></div>
        
        <div class="sensor-body" style="position: relative; flex: 1; overflow: hidden; display: flex; flex-direction: column;">
          <div class="loading-overlay" v-if="isLoading">
            <div class="spinner"></div>
            <span>列表加载中...</span>
          </div>

          <div class="sensor-info-box" ref="sensorBoxRef" @mouseenter="isSensorHover = true" @mouseleave="isSensorHover = false">
            <div class="info-list-container" v-if="visibleSensors.length > 0">
              <div v-for="sensor in visibleSensors" :key="sensor.sensorId" class="info-list-item">
                <div class="item-header"><span class="item-name">{{ sensor.sensorName }}</span></div>
              </div>
            </div>
            <div v-else class="empty-text">无显示传感器</div>
          </div>
        </div>

      </div>
    </div>

    <div class="side-panel right-panel">
      <div class="glass-panel full-height telemetry-panel">
        <div class="expand-btn" @click="openModal('data')" title="配置显示">
          <svg viewBox="0 0 24 24" width="100%" height="100%" stroke="currentColor" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round"><path d="M15 3h6v6M9 21H3v-6M21 3l-7 7M3 21l7-7" /></svg>
        </div>
        <div class="corner top-left"></div><div class="corner top-right"></div><div class="corner bottom-left"></div><div class="corner bottom-right"></div>
        <div class="panel-header highlight-theme"><div class="ph-content"><span class="ph-title">实时数据监测</span><span class="ph-en">WATER TELEMETRY</span></div></div>
        <div class="tech-separator highlight-sep"></div>

        <div class="reliability-strip">
          <span><i></i>LoRa 轮询</span>
          <span><i></i>边缘去噪</span>
          <span><i></i>弱网补发</span>
        </div>
        
        <div class="telemetry-body" style="position: relative; flex: 1; overflow: hidden; display: flex; flex-direction: column;">
          
          <div class="loading-overlay" v-if="isLoading">
            <div class="spinner"></div>
            <span>数据加载中...</span>
          </div>

          <div class="offline-banner" v-if="isLongOffline && !isLoading">
            <svg viewBox="0 0 24 24" width="18" height="18" stroke="currentColor" stroke-width="2" fill="none"><path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg>
            <span>此网关已离线超过1小时，请检查设备供电或网络</span>
          </div>

          <div class="gw-quick-stats" v-if="currentGateway && !isLoading">
            <div class="stat-pill">
              <svg class="stat-icon text-yellow" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M13 2L3 14h9l-1 8 10-12h-9l1-8z"/></svg>
              <div class="stat-info">
                <span class="stat-label">边缘节点电压</span>
                <div class="stat-val-box">
                  <span class="stat-value">{{ gwVoltage }}</span>
                  <span class="stat-unit">V</span>
                </div>
              </div>
            </div>
            <div class="stat-pill">
              <svg class="stat-icon text-cyan" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M2 20h.01M7 20v-4M12 20v-8M17 20V8M22 4v16"/></svg>
              <div class="stat-info">
                <span class="stat-label">蜂窝链路质量</span>
                <div class="stat-val-box">
                  <span class="stat-value">{{ gwSignal }}</span>
                  <span class="stat-unit">%</span>
                </div>
              </div>
            </div>
          </div>

          <div class="data-box" ref="dataBoxRef" @mouseenter="isDataHover = true" @mouseleave="isDataHover = false">
            <div class="sensor-list" v-if="visibleSensors.length > 0">
              <div v-for="sensor in visibleSensors" :key="sensor.sensorId" class="sensor-card-group">
                <div class="group-header">
                  <span class="g-name">{{ sensor.sensorName }}</span>
                </div>
                <div class="group-items">
                  <div v-for="(item, index) in sensor.dataList" :key="index" class="data-item-pill">
                    <span class="d-label">{{ item.label }}</span>
                    <div class="d-right">
                      <span class="d-value">{{ item.value }}</span>
                      <span class="d-unit">{{ item.unit }}</span>
                    </div>
                  </div>
                  <div v-if="!sensor.dataList || sensor.dataList.length === 0" class="no-data-text">
                    近一小时内无数据
                  </div>
                </div>
              </div>
            </div>
            <div v-else class="empty-tip">
              {{ isLongOffline ? '由于网关离线，暂无近期数据' : '暂无数据' }}
            </div>
          </div>
        </div>

      </div>
    </div>

    <Teleport to="body">
      <transition name="modal-fade">
        <div v-if="showModal" class="modal-backdrop" @click.self="closeModal">
          <div class="modal-container glass-panel">
            <div class="modal-header">
              <div class="modal-title">
                <span v-if="activeModalType === 'stationInfo'">监测站点详细信息</span>
                <span v-else-if="activeModalType === 'gatewayInfo'">接入网关详细信息</span>
                <span v-else-if="activeModalType === 'list'">传感器列表配置</span>
                <span v-else-if="activeModalType === 'data'">数据参数监控配置</span>
              </div>
              <button class="modal-close-btn" @click="closeModal">✕</button>
            </div>

            <div class="modal-body">
              <div v-if="activeModalType === 'stationInfo'" class="modal-info-content">
                <div class="modal-section">
                  <h3 class="section-head">监测站点信息</h3>
                  <div class="info-grid-large" v-if="currentStation">
                    <div class="info-item"><span class="label">站点名称</span><span class="value">{{ currentStation.stationName }}</span></div>
                  </div>
                </div>
              </div>

              <div v-if="activeModalType === 'gatewayInfo'" class="modal-info-content">
                <div class="modal-section">
                  <h3 class="section-head text-cyan">接入网关信息</h3>
                  <div class="info-grid-large" v-if="currentGateway">
                    <div class="info-item"><span class="label">网关名称</span><span class="value">{{ currentGateway.gatewayName }}</span></div>
                    <div class="info-item"><span class="label">在线状态</span><span class="value" :class="currentGatewayStatus.class">{{ currentGatewayStatus.text }}</span></div>
                    <div class="info-item"><span class="label">上报周期</span><span class="value font-mono">{{ currentGateway.gatewayPeriod || '-' }} 分钟</span></div>
                    <div class="info-item"><span class="label">运行模式</span><span class="value">采集模式</span></div>
                    <div class="info-item"><span class="label">最后上报</span><span class="value font-mono">{{ currentGateway.lastReportTime }}</span></div>
                  </div>
                </div>
              </div>

              <div v-if="activeModalType === 'list'" class="modal-list-content">
                <table class="cyber-table">
                  <thead>
                    <tr>
                      <th>名称</th>
                      <th style="width: 100px; text-align: center;">显示/隐藏</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr v-for="s in currentSensors" :key="s.sensorId" :class="{ 'tr-hidden': hiddenSensorIds.has(s.sensorId) }">
                      <td>{{ s.sensorName }}</td>
                      <td style="text-align: center;">
                        <div class="visibility-toggle" @click.stop="toggleSensorVisibility(s.sensorId)" title="切换显示">
                          <svg v-if="!hiddenSensorIds.has(s.sensorId)" viewBox="0 0 24 24" width="20" height="20" stroke="currentColor" stroke-width="2" fill="none" class="text-cyan"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"></path><circle cx="12" cy="12" r="3"></circle></svg>
                          <svg v-else viewBox="0 0 24 24" width="20" height="20" stroke="currentColor" stroke-width="2" fill="none" class="text-gray"><path d="M17.94 17.94A10.07 10.07 0 0 1 12 20c-7 0-11-8-11-8a18.45 18.45 0 0 1 5.06-5.94M9.9 4.24A9.12 9.12 0 0 1 12 4c7 0 11 8 11 8a18.5 18.5 0 0 1-2.16 3.19m-6.72-1.07a3 3 0 1 1-4.24-4.24"></path><line x1="1" y1="1" x2="23" y2="23"></line></svg>
                        </div>
                      </td>
                    </tr>
                  </tbody>
                </table>
              </div>

              <div v-if="activeModalType === 'data'" class="modal-data-content">
                <div v-if="currentSensors.length > 0" class="modal-sensor-list">
                  <div v-for="s in currentSensors" :key="s.sensorId" class="modal-sensor-group">
                    <div class="modal-group-header">
                      <span class="mg-name">{{ s.sensorName }}</span>
                    </div>
                    <div class="modal-group-grid">
                      <div 
                        v-for="(item, idx) in s.dataList" 
                        :key="idx" 
                        class="data-card-mini"
                        :class="{ 'card-hidden': hiddenDataKeys.has(`${s.sensorId}_${item.dataType}`) }"
                      >
                        <div class="card-toggle-btn" @click.stop="toggleDataVisibility(s.sensorId, item.dataType)">
                          <svg v-if="!hiddenDataKeys.has(`${s.sensorId}_${item.dataType}`)" viewBox="0 0 24 24" width="14" height="14" stroke="currentColor" stroke-width="2" fill="none" class="text-cyan"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"></path><circle cx="12" cy="12" r="3"></circle></svg>
                          <svg v-else viewBox="0 0 24 24" width="14" height="14" stroke="currentColor" stroke-width="2" fill="none" class="text-gray"><path d="M17.94 17.94A10.07 10.07 0 0 1 12 20c-7 0-11-8-11-8a18.45 18.45 0 0 1 5.06-5.94M9.9 4.24A9.12 9.12 0 0 1 12 4c7 0 11 8 11 8a18.5 18.5 0 0 1-2.16 3.19m-6.72-1.07a3 3 0 1 1-4.24-4.24"></path><line x1="1" y1="1" x2="23" y2="23"></line></svg>
                        </div>
                        <div class="mini-head">{{ item.label }}</div>
                        <div class="mini-main">
                          <span class="mini-val">{{ item.value }}</span>
                          <span class="mini-unit">{{ item.unit }}</span>
                        </div>
                      </div>
                      <div v-if="!s.dataList || s.dataList.length === 0" class="modal-no-data">
                        近一小时内无数据
                      </div>
                    </div>
                  </div>
                </div>
                <div v-else class="empty-text">暂无传感器数据</div>
              </div>

            </div>
          </div>
        </div>
      </transition>
    </Teleport>

  </div>
</template>

<style scoped>



.loading-overlay {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  
  
  background: rgba(2, 6, 23, 0.85);
  
  
  background-image: 
    linear-gradient(rgba(34, 211, 238, 0.03) 1px, transparent 1px),
    linear-gradient(90deg, rgba(34, 211, 238, 0.03) 1px, transparent 1px);
  background-size: 20px 20px;

  backdrop-filter: blur(4px);
  z-index: 10;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  color: #22d3ee;
  font-size: 1.6vh;
  gap: 1.5vh;
  
  box-shadow: inset 0 0 20px rgba(34, 211, 238, 0.05);
}


.spinner {
  width: 3vh;
  height: 3vh;
  border: 0.3vh solid rgba(34, 211, 238, 0.3);
  border-top-color: #22d3ee;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  box-shadow: 0 0 10px rgba(34, 211, 238, 0.2);
}

@keyframes spin {
  to { transform: rotate(360deg); }
}


.offline-banner {
  background: rgba(239, 68, 68, 0.15);
  border: 0.1vh solid rgba(239, 68, 68, 0.4);
  color: #fca5a5;
  padding: 1vh;
  margin: 0.5vh 0.5vw 1vh 0;
  border-radius: 0.5vh;
  display: flex;
  align-items: center;
  gap: 1vh;
  font-size: 1.4vh;
  flex-shrink: 0;
  animation: pulse-red 2s infinite;
  
  backdrop-filter: blur(2px);
}

@keyframes pulse-red {
  0% { box-shadow: 0 0 0 0 rgba(239, 68, 68, 0.2); }
  70% { box-shadow: 0 0 0 5px rgba(239, 68, 68, 0); }
  100% { box-shadow: 0 0 0 0 rgba(239, 68, 68, 0); }
}




.screen-layout-container {
  position: fixed;
  top: 0;
  left: 0;
  width: 100vw;
  height: 100vh;
  pointer-events: none;
  z-index: 20;
  overflow: hidden;
}


.header-date {
  position: fixed;
  top: 1vh;
  left: 1.5vw;
  z-index: 100;
  pointer-events: auto;
  display: flex;
  flex-direction: column;
  gap: 0.5vh;
}

.date-row {
  font-family: 'Consolas', 'YouSheBiaoTiHei', sans-serif;
  font-size: 2.2vh;
  color: #ffffff;
  font-weight: bold;
  letter-spacing: 0.1vw;
  text-shadow: 0 0 1vh rgba(34, 211, 238, 0.8);
  line-height: 1;
}

.time-row {
  font-family: 'Consolas', monospace;
  font-size: 1.8vh;
  color: #22d3ee;
  font-weight: bold;
  letter-spacing: 0.1vw;
  text-shadow: 0 0 0.5vh rgba(34, 211, 238, 0.6);
  line-height: 1;
}


.top-control-wrapper {
  position: fixed;
  top: 10vh;
  left: 50%;
  transform: translateX(-50%);
  z-index: 100;
  pointer-events: auto;
}

.top-control-bar {
  display: flex;
  align-items: center;
  gap: 1vw;
  background: rgba(2, 6, 23, 0.8);
  border: 0.1vh solid rgba(34, 211, 238, 0.3);
  padding: 0 1.5vw;
  height: 4vh;
  border-radius: 2vh;
  backdrop-filter: blur(0.8vh);
  box-shadow: 0 0.5vh 2vh rgba(0, 0, 0, 0.5);
}

.mini-select-group {
  display: flex;
  align-items: center;
  gap: 0.5vw;
}

.mini-label {
  font-size: 1.6vh;
  color: #94a3b8;
  white-space: nowrap;
}

.mini-select-wrapper {
  position: relative;
  width: 12vw;
}

.mini-select-wrapper select {
  width: 100%;
  height: 2.8vh;
  background: rgba(0, 0, 0, 0.3);
  border: 0.1vh solid rgba(34, 211, 238, 0.2);
  color: #e2e8f0;
  padding: 0 1.5vw 0 0.5vw;
  font-size: 1.3vh;
  border-radius: 0.4vh;
  appearance: none;
  outline: none;
  font-family: 'Segoe UI', sans-serif;
  cursor: pointer;
}

.mini-select-wrapper select:focus {
  border-color: #22d3ee;
  background: rgba(2, 6, 23, 0.9);
}

.mini-arrow {
  position: absolute;
  right: 0.4vw;
  top: 50%;
  transform: translateY(-50%);
  color: #22d3ee;
  font-size: 1vh;
  pointer-events: none;
}

.mini-divider {
  width: 0.1vh;
  height: 2vh;
  background: rgba(255, 255, 255, 0.2);
}


.side-panel {
  position: fixed;
  top: 10vh;
  bottom: 2vh;
  width: 23vw;
  pointer-events: none;
  display: flex;
  flex-direction: column;
  gap: 0.8vh;
}

.left-panel {
  left: 0.5vw;
}

.right-panel {
  right: 0.5vw;
}

.glass-panel {
  pointer-events: auto;
  width: 100%;
  background: linear-gradient(135deg, rgba(2, 6, 23, 0.9) 0%, rgba(10, 25, 45, 0.9) 100%);
  border: 0.1vh solid rgba(34, 211, 238, 0.3);
  border-radius: 0.6vh;
  padding: 1.5vh;
  backdrop-filter: blur(0.5vh);
  box-shadow: 0 1vh 3vh rgba(0, 0, 0, 0.4);
  display: flex;
  flex-direction: column;
  overflow: hidden;
  position: relative;
}

.auto-height {
  flex: 0 0 auto;
}

.flex-fill {
  flex: 1;
  min-height: 0;
}

.full-height {
  flex: 1;
  height: 100%;
}


.expand-btn {
  position: absolute;
  top: 0.7vh;
  right: 0.8vh;
  width: 2.2vh;
  height: 2.5vh;
  color: rgba(34, 211, 238, 0.6);
  cursor: pointer;
  transition: all 0.3s;
  z-index: 50;
}

.expand-btn:hover {
  color: #22d3ee;
  transform: scale(1.1);
  filter: drop-shadow(0 0 0.5vh #22d3ee);
}

.corner {
  position: absolute;
  width: 1vh;
  height: 1vh;
  border: 0.2vh solid #22d3ee;
  z-index: 1;
}

.top-left {
  top: 0;
  left: 0;
  border-bottom: none;
  border-right: none;
  border-radius: 0.5vh 0 0 0;
}

.top-right {
  top: 0;
  right: 0;
  border-bottom: none;
  border-left: none;
  border-radius: 0 0.5vh 0 0;
}

.bottom-left {
  bottom: 0;
  left: 0;
  border-top: none;
  border-right: none;
  border-radius: 0 0 0 0.5vh;
}

.bottom-right {
  bottom: 0;
  right: 0;
  border-top: none;
  border-left: none;
  border-radius: 0 0 0.5vh 0;
}


.panel-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: linear-gradient(90deg, rgba(255, 255, 255, 0.05), transparent);
  padding: 0.8vh 1vh;
  border-left: 0.4vh solid #e2e8f0;
  margin-bottom: 0;
  border-radius: 0 0.5vh 0.5vh 0;
}

.ph-content {
  display: flex;
  align-items: baseline;
  gap: 0.8vh;
}

.ph-title {
  font-size: 2.0vh;
  font-weight: bold;
  color: #e2e8f0;
  letter-spacing: 0.1vw;
  font-family: 'YouSheBiaoTiHei', 'Microsoft YaHei', sans-serif;
}

.ph-en {
  font-size: 1.2vh;
  color: #64748b;
  font-family: 'Segoe UI', monospace;
  font-weight: bold;
  opacity: 0.8;
}

.cyan-theme {
  border-left-color: #22d3ee;
}

.cyan-theme .ph-title {
  color: #22d3ee;
}

.blue-theme {
  border-left-color: #3b82f6;
}

.blue-theme .ph-title {
  color: #3b82f6;
}

.highlight-theme {
  border-left-color: #60a5fa;
}

.highlight-theme .ph-title {
  color: #60a5fa;
}

.tech-separator {
  height: 0.2vh;
  width: 100%;
  background: linear-gradient(90deg, rgba(255, 255, 255, 0.3), transparent);
  margin-bottom: 1.5vh;
  opacity: 0.8;
  box-shadow: 0 0.1vh 0.3vh rgba(0, 0, 0, 0.2);
}

.cyan-sep {
  background: linear-gradient(90deg, #22d3ee, transparent);
  box-shadow: 0 0 0.5vh rgba(34, 211, 238, 0.3);
}

.blue-sep {
  background: linear-gradient(90deg, #3b82f6, transparent);
  box-shadow: 0 0 0.5vh rgba(59, 130, 246, 0.3);
}

.highlight-sep {
  background: linear-gradient(90deg, #60a5fa, transparent);
  box-shadow: 0 0 0.5vh rgba(96, 165, 250, 0.3);
}


.info-grid-large {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 2vh;
}

.info-grid-large .info-item {
  display: flex;
  flex-direction: column;
  background: rgba(255, 255, 255, 0.05);
  padding: 1.5vh;
  border-radius: 0.5vh;
}

.info-grid-large .label {
  font-size: 1.8vh;
  color: #94a3b8;
  margin-bottom: 0.5vh;
}

.info-grid-large .value {
  font-size: 2.2vh;
  color: #fff;
  font-weight: bold;
}


.sensor-info-box {
  flex: 1;
  overflow-y: auto;
  padding-right: 0.5vh;
  scrollbar-gutter: stable;
}

.info-list-container {
  display: flex;
  flex-direction: column;
  gap: 0.8vh;
}

.info-list-item {
  background: rgba(255, 255, 255, 0.03);
  border-left: 0.3vh solid #3b82f6;
  padding: 0.8vh;
  border-radius: 0 0.5vh 0.5vh 0;
  transition: opacity 0.3s;
}


.tr-hidden {
  opacity: 0.4;
  background: rgba(0,0,0,0.3);
}

.item-header {
  display: flex;
  justify-content: space-between;
  margin-bottom: 0.4vh;
}

.item-name {
  color: #e2e8f0;
  font-size: 1.7vh;
  font-weight: bold;
}


.visibility-toggle {
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 0 0.2vh;
  transition: transform 0.2s;
}

.visibility-toggle:hover {
  transform: scale(1.2);
}

.item-details {
  display: flex;
  align-items: center;
  font-size: 1.5vh;
  color: #94a3b8;
}

.item-label {
  margin-right: 0.3vh;
}

.item-val {
  color: #cbd5e1;
}

.empty-text {
  font-size: 1.6vh;
  color: #64748b;
  text-align: center;
  margin-top: 2vh;
}


.data-box {
  flex: 1;
  overflow-y: auto;
  padding-right: 0.5vw;
  min-height: 10vh;
  scrollbar-gutter: stable;
}

.sensor-list {
  display: flex;
  flex-direction: column;
  gap: 1vh;
}

.sensor-card-group {
  background: rgba(34, 211, 238, 0.05);
  border: 0.1vh solid rgba(34, 211, 238, 0.2);
  border-radius: 0.8vh;
  padding: 1vh;
  margin-bottom: 0.3vh;
}

.group-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1vh;
  border-bottom: 0.1vh dashed rgba(34, 211, 238, 0.3);
  padding-bottom: 0.5vh;
}

.g-name {
  color: #fff;
  font-weight: bold;
  font-size: 1.8vh;
}

.g-model {
  color: #94a3b8;
  font-size: 1.4vh;
}

.group-items {
  display: flex;
  flex-direction: column;
  gap: 0.8vh;
}

.data-item-pill {
  background: rgba(0, 0, 0, 0.2);
  border-radius: 0.5vh;
  padding: 0.6vh 1vh;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.d-label {
  color: #94a3b8;
  font-size: 1.5vh;
}

.d-right {
  display: flex;
  align-items: baseline;
}

.d-value {
  color: #22d3ee;
  font-size: 2.2vh;
  font-weight: bold;
  font-family: 'Consolas', monospace;
  margin-right: 0.3vw;
}

.d-unit {
  color: #64748b;
  font-size: 1.4vh;
}

.no-data-text {
  color: #64748b;
  font-size: 1.4vh;
  font-style: italic;
  text-align: center;
  padding: 0.5vh;
}

.empty-tip {
  text-align: center;
  color: #64748b;
  font-size: 1.8vh;
  padding: 2vh;
  border: 0.1vh dashed rgba(255, 255, 255, 0.1);
  border-radius: 0.5vh;
}


.modal-fade-enter-active,
.modal-fade-leave-active {
  transition: opacity 0.3s ease;
}

.modal-fade-enter-from,
.modal-fade-leave-to {
  opacity: 0;
}

.modal-backdrop {
  position: fixed;
  top: 0;
  left: 0;
  width: 100vw;
  height: 100vh;
  background: rgba(0, 0, 0, 0.7);
  backdrop-filter: blur(0.3vh);
  z-index: 9999;
  display: flex;
  justify-content: center;
  align-items: center;
}

.modal-container {
  width: 60vw;
  max-width: 80vw;
  height: 70vh;
  pointer-events: auto;
  border: 0.2vh solid #22d3ee;
  box-shadow: 0 0 5vh rgba(34, 211, 238, 0.2);
  display: flex;
  flex-direction: column;
}

.modal-header {
  flex-shrink: 0;
  height: 6vh;
  display: flex;
  justify-content: space-between;
  align-items: center;
  border-bottom: 0.1vh solid rgba(34, 211, 238, 0.3);
  padding: 0 2vh;
  background: rgba(34, 211, 238, 0.1);
}

.modal-title {
  font-size: 2.4vh;
  font-weight: bold;
  color: #fff;
  text-shadow: 0 0 1vh #22d3ee;
}

.modal-close-btn {
  background: none;
  border: none;
  font-size: 3vh;
  color: #94a3b8;
  cursor: pointer;
  transition: color 0.2s;
}

.modal-close-btn:hover {
  color: #ef4444;
}

.modal-body {
  flex: 1;
  padding: 3vh;
  overflow-y: auto;
}

.modal-section {
  margin-bottom: 4vh;
}

.section-head {
  font-size: 2.4vh;
  color: #e2e8f0;
  border-left: 0.5vh solid #e2e8f0;
  padding-left: 1vh;
  margin-bottom: 2vh;
}

.section-head.text-cyan {
  border-color: #22d3ee;
  color: #22d3ee;
}

.cyber-table {
  width: 100%;
  border-collapse: collapse;
  color: #fff;
}

.cyber-table th {
  text-align: left;
  padding: 1.5vh;
  border-bottom: 0.2vh solid #22d3ee;
  color: #22d3ee;
  font-size: 1.8vh;
}

.cyber-table td {
  padding: 1.5vh;
  border-bottom: 0.1vh solid rgba(255, 255, 255, 0.1);
  font-size: 1.7vh;
}

.text-green {
  color: #22c55e;
}

.text-red {
  color: #ef4444;
}

.text-gray {
  color: #94a3b8;
}

.modal-sensor-list {
  display: flex;
  flex-wrap: wrap;
  align-items: flex-start;
  align-content: flex-start;
  gap: 1.2vh 0.8vw;
}

.modal-sensor-group {
  flex: 0 1 auto;
  width: max-content;
  min-width: 12vw;
  max-width: 18vw;
  background: rgba(34, 211, 238, 0.05);
  border: 0.1vh solid rgba(34, 211, 238, 0.2);
  border-radius: 0.8vh;
  padding: 1vh;
}

.modal-group-header {
  display: flex;
  align-items: baseline;
  gap: 1vw;
  margin-bottom: 1vh;
  border-bottom: 0.1vh dashed rgba(34, 211, 238, 0.3);
  padding-bottom: 0.5vh;
}

.mg-name {
  font-size: 2vh;
  font-weight: bold;
  color: white;
}

.mg-model {
  font-size: 1.4vh;
  color: #94a3b8;
}

.modal-group-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(9vw, max-content));
  gap: 1vh;
}

.modal-no-data {
  grid-column: 1 / -1;
  text-align: center;
  color: #64748b;
  font-style: italic;
  padding: 1vh;
  font-size: 1.4vh;
}

.data-card-mini {
  background: rgba(34, 211, 238, 0.05);
  border: 0.1vh solid rgba(34, 211, 238, 0.3);
  padding: 1vh;
  border-radius: 0.5vh;
  text-align: center;
  position: relative;
  transition: all 0.3s;
}


.card-hidden {
  opacity: 0.4;
  filter: grayscale(1);
}

.card-toggle-btn {
  position: absolute;
  top: 0.5vh;
  right: 0.5vh;
  cursor: pointer;
  opacity: 0.6;
  transition: all 0.2s;
}

.card-toggle-btn:hover {
  opacity: 1;
  transform: scale(1.1);
}

.data-card-mini .mini-head {
  font-size: 1.6vh;
  color: #94a3b8;
  margin-bottom: 0.5vh;
}

.data-card-mini .mini-val {
  font-size: 3vh;
  color: #22d3ee;
  font-weight: bold;
  font-family: 'Consolas', monospace;
}

.data-card-mini .mini-unit {
  font-size: 1.4vh;
  color: #64748b;
  margin-left: 0.3vh;
}


.sensor-info-box::-webkit-scrollbar,
.data-box::-webkit-scrollbar {
  display: none;
  width: 0;
  height: 0;
}

.sensor-info-box,
.data-box {
  scrollbar-width: none;
}


.station-visual-box {
  display: flex;
  flex-direction: column;
  gap: 1.5vh;
  padding: 0.5vh 0;
}

.visual-row {
  display: flex;
  align-items: center;
  gap: 1vw;
  background: linear-gradient(90deg, rgba(255, 255, 255, 0.03), transparent);
  padding: 1vh;
  border-radius: 0.5vh;
  border-left: 0.3vh solid #94a3b8;
}

.icon-wrapper {
  width: 4vh;
  height: 4vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(0, 0, 0, 0.3);
  border-radius: 50%;
  color: #94a3b8;
}

.icon-wrapper svg {
  width: 2.2vh;
  height: 2.2vh;
}

.name-icon {
  color: #22d3ee;
  box-shadow: 0 0 1vh rgba(34, 211, 238, 0.2);
}

.loc-icon {
  color: #f59e0b;
  box-shadow: 0 0 1vh rgba(245, 158, 11, 0.2);
}

.coord-icon {
  color: #3b82f6;
  box-shadow: 0 0 1vh rgba(59, 130, 246, 0.2);
}

.text-wrapper {
  display: flex;
  flex-direction: column;
  flex: 1;
  overflow: hidden;
}

.v-label {
  font-size: 1.3vh;
  color: #64748b;
  margin-bottom: 0.3vh;
  text-transform: uppercase;
  letter-spacing: 0.05vw;
}

.v-value {
  font-size: 1.8vh;
  color: #e2e8f0;
  font-weight: bold;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.text-highlight {
  color: #22d3ee;
  text-shadow: 0 0 0.5vh rgba(34, 211, 238, 0.4);
}

.font-mono {
  font-family: 'Consolas', monospace;
}

.coord-box {
  display: flex;
  align-items: center;
  gap: 0.5vw;
}

.c-val {
  font-family: 'Consolas', monospace;
  font-size: 1.7vh;
  color: #cbd5e1;
}

.c-sep {
  color: #475569;
  font-size: 1.4vh;
}


.gateway-visual-box {
  display: flex;
  flex-direction: column;
  gap: 1vh;
}

.gw-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 1vh;
}

.gw-card {
  background: rgba(34, 211, 238, 0.05);
  border: 0.1vh solid rgba(34, 211, 238, 0.2);
  border-radius: 0.5vh;
  padding: 1vh;
  display: flex;
  align-items: center;
  gap: 0.8vw;
  transition: all 0.3s;
}

.gw-card:hover {
  background: rgba(34, 211, 238, 0.1);
  border-color: rgba(34, 211, 238, 0.5);
}

.gw-icon {
  color: #22d3ee;
  opacity: 0.7;
  display: flex;
  align-items: center;
}

.gw-icon svg {
  width: 2.5vh;
  height: 2.5vh;
}

.gw-info {
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.gw-label {
  font-size: 1.2vh;
  color: #64748b;
  margin-bottom: 0.2vh;
}

.gw-val {
  font-size: 1.6vh;
  color: #e2e8f0;
  font-weight: bold;
  white-space: nowrap;
}

.text-cyan {
  color: #22d3ee;
  text-shadow: 0 0 0.5vh rgba(34, 211, 238, 0.4);
}

.gw-status-bar {
  margin-top: 0.5vh;
  background: linear-gradient(90deg, rgba(34, 211, 238, 0.1), transparent);
  border-left: 0.2vh solid #22d3ee;
  padding: 0.8vh;
  border-radius: 0 0.5vh 0.5vh 0;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.bar-label {
  display: flex;
  align-items: center;
  gap: 0.5vh;
  font-size: 1.4vh;
  color: #94a3b8;
}

.w-icon {
  width: 1.6vh;
  height: 1.6vh;
}

.bar-val {
  font-size: 1.6vh;
  color: #22d3ee;
  font-weight: bold;
}

.status-dot {
  width: 0.8vh;
  height: 0.8vh;
  background: #22d3ee;
  border-radius: 50%;
  box-shadow: 0 0 0.8vh #22d3ee;
  animation: pulse 2s infinite;
}

@keyframes pulse {
  0% {
    transform: scale(0.95);
    opacity: 0.7;
  }

  50% {
    transform: scale(1.1);
    opacity: 1;
  }

  100% {
    transform: scale(0.95);
    opacity: 0.7;
  }
}


.gw-quick-stats {
  display: flex;
  gap: 1vh;
  margin: 0.5vh 0.5vw 1vh 0;
  flex-shrink: 0;
}

.stat-pill {
  flex: 1;
  background: rgba(34, 211, 238, 0.05);
  border: 0.1vh solid rgba(34, 211, 238, 0.2);
  border-radius: 0.8vh;
  padding: 1vh;
  display: flex;
  align-items: center;
  gap: 1.2vh;
  transition: all 0.3s;
}

.stat-pill:hover {
  background: rgba(34, 211, 238, 0.1);
  border-color: rgba(34, 211, 238, 0.4);
}

.stat-icon {
  width: 2.8vh;
  height: 2.8vh;
  opacity: 0.9;
}

.text-yellow {
  color: #facc15;
  text-shadow: 0 0 0.5vh rgba(250, 204, 21, 0.4);
}

.stat-info {
  display: flex;
  flex-direction: column;
}

.stat-label {
  font-size: 1.3vh;
  color: #94a3b8;
  margin-bottom: 0.2vh;
}

.stat-val-box {
  display: flex;
  align-items: baseline;
  gap: 0.4vh;
}

.stat-value {
  font-size: 2.2vh;
  color: #fff;
  font-weight: bold;
  font-family: 'Consolas', monospace;
}

.stat-unit {
  font-size: 1.2vh;
  color: #64748b;
}


.screen-layout-container {
  --water-mint: #58e6c8;
  --water-cyan: #55dff2;
  --water-blue: #3a9eea;
  --water-deep: #031c2b;
  --water-panel: rgba(4, 31, 45, 0.92);
  --water-line: rgba(91, 229, 202, 0.34);
  font-family: 'Microsoft YaHei', 'Segoe UI', sans-serif;
}


.screen-layout-container > .header-date {
  display: none;
}

.top-control-wrapper {
  top: 10.2vh;
}

.top-control-bar {
  height: 4.2vh;
  padding: 0 1.25vw;
  border: 0.1vh solid rgba(89, 230, 200, 0.36);
  border-radius: 0.9vh;
  background: linear-gradient(135deg, rgba(4, 29, 43, 0.94), rgba(4, 55, 61, 0.9));
  box-shadow: 0 0.8vh 2.6vh rgba(0, 18, 29, 0.5), inset 0 0 1.6vh rgba(72, 219, 190, 0.06);
  backdrop-filter: blur(1.2vh);
}

.top-control-bar::before,
.top-control-bar::after {
  content: '';
  width: 1.5vw;
  height: 0.12vh;
  background: linear-gradient(90deg, transparent, var(--water-mint));
}

.top-control-bar::after {
  transform: rotate(180deg);
}

.mini-label {
  color: #94cfc3;
  font-size: 1.35vh;
  font-weight: 600;
  letter-spacing: 0.08em;
}

.mini-select-wrapper {
  width: 12.5vw;
}

.mini-select-wrapper select {
  border-color: rgba(86, 226, 199, 0.25);
  border-radius: 0.5vh;
  background: rgba(1, 22, 34, 0.72);
  color: #e2fff8;
}

.mini-select-wrapper select:focus {
  border-color: var(--water-mint);
  background: rgba(3, 37, 49, 0.96);
  box-shadow: 0 0 0.8vh rgba(88, 230, 200, 0.16);
}

.mini-arrow {
  color: var(--water-mint);
}

.mini-divider {
  background: linear-gradient(transparent, rgba(87, 229, 200, 0.5), transparent);
}

.side-panel {
  top: 10.8vh;
  bottom: 1.5vh;
  width: 23.2vw;
  gap: 1vh;
}

.left-panel { left: 0.55vw; }
.right-panel { right: 0.55vw; }

.glass-panel {
  padding: 1.35vh;
  border: 0.1vh solid var(--water-line);
  border-radius: 1.15vh;
  background:
    radial-gradient(circle at 100% 0%, rgba(40, 163, 151, 0.13), transparent 35%),
    linear-gradient(145deg, rgba(3, 25, 40, 0.96), rgba(4, 48, 55, 0.88));
  box-shadow:
    0 1.3vh 3.2vh rgba(0, 13, 24, 0.48),
    inset 0 0 2.8vh rgba(46, 189, 170, 0.045);
  backdrop-filter: blur(0.9vh) saturate(1.15);
}

.glass-panel::before {
  content: '';
  position: absolute;
  top: 0;
  left: 8%;
  right: 8%;
  height: 0.12vh;
  background: linear-gradient(90deg, transparent, rgba(104, 245, 215, 0.85), transparent);
  pointer-events: none;
}

.left-panel .glass-panel:nth-child(1) {
  border-left-color: rgba(84, 222, 236, 0.58);
}

.left-panel .glass-panel:nth-child(2) {
  border-left-color: rgba(88, 230, 200, 0.72);
}

.left-panel .glass-panel:nth-child(3) {
  border-left-color: rgba(74, 158, 234, 0.7);
}

.right-panel .glass-panel {
  border-right-color: rgba(88, 230, 200, 0.72);
}

.corner {
  width: 1.2vh;
  height: 1.2vh;
  border-color: var(--water-mint);
  opacity: 0.52;
}

.expand-btn {
  top: 0.85vh;
  right: 0.9vh;
  color: rgba(106, 232, 207, 0.62);
}

.expand-btn:hover {
  color: #91f4df;
  filter: drop-shadow(0 0 0.6vh rgba(88, 230, 200, 0.8));
}

.panel-header {
  min-height: 3.4vh;
  padding: 0.55vh 0.9vh;
  border-left-color: var(--water-mint);
  border-radius: 0.55vh;
  background: linear-gradient(90deg, rgba(34, 143, 133, 0.18), rgba(18, 81, 99, 0.05) 70%, transparent);
}

.ph-title,
.cyan-theme .ph-title,
.blue-theme .ph-title,
.highlight-theme .ph-title {
  color: #dffcf6;
  font-size: 1.85vh;
  letter-spacing: 0.08em;
  text-shadow: 0 0 0.7vh rgba(85, 225, 198, 0.25);
}

.ph-en {
  color: #6ba99f;
  font-size: 1vh;
  letter-spacing: 0.08em;
}

.cyan-theme { border-left-color: var(--water-mint); }
.blue-theme { border-left-color: var(--water-blue); }
.highlight-theme { border-left-color: #6be7c8; }

.tech-separator,
.cyan-sep,
.blue-sep,
.highlight-sep {
  height: 0.1vh;
  margin-bottom: 1.1vh;
  background: linear-gradient(90deg, rgba(87, 230, 200, 0.72), rgba(67, 170, 199, 0.22), transparent);
  box-shadow: none;
}

.station-visual-box,
.gateway-visual-box {
  gap: 0.65vh;
}

.visual-row {
  border-left-color: rgba(85, 223, 242, 0.58);
  border-radius: 0.65vh;
  background: linear-gradient(90deg, rgba(35, 135, 140, 0.13), rgba(5, 39, 53, 0.2));
}

.icon-wrapper {
  background: rgba(7, 45, 58, 0.78);
  border: 0.1vh solid rgba(86, 226, 199, 0.24);
}

.name-icon,
.loc-icon,
.coord-icon {
  color: var(--water-mint);
  box-shadow: 0 0 1vh rgba(79, 220, 194, 0.12);
}

.v-label,
.gw-label,
.item-label,
.d-label {
  color: #79aaad;
}

.v-value,
.gw-val,
.item-name {
  color: #e6fff9;
}

.text-highlight,
.text-cyan,
.bar-val {
  color: #5ce8cb;
  text-shadow: 0 0 0.6vh rgba(88, 230, 200, 0.3);
}

.gw-card {
  border-left-color: rgba(88, 230, 200, 0.58);
  border-radius: 0.65vh;
  background: rgba(5, 43, 55, 0.58);
}

.gw-icon {
  color: #59dfc5;
  background: rgba(2, 25, 38, 0.58);
}

.gw-status-bar {
  border-left-color: var(--water-mint);
  border-radius: 0.6vh;
  background: linear-gradient(90deg, rgba(30, 139, 126, 0.17), rgba(9, 45, 59, 0.2));
}

.info-list-item {
  margin-bottom: 0.7vh;
  border: 0.1vh solid rgba(80, 211, 190, 0.14);
  border-left: 0.3vh solid rgba(74, 158, 234, 0.68);
  border-radius: 0.65vh;
  background: linear-gradient(100deg, rgba(6, 47, 60, 0.72), rgba(3, 28, 44, 0.55));
}

.info-list-item:hover {
  border-color: rgba(88, 230, 200, 0.38);
  background: rgba(16, 81, 84, 0.42);
}

.reliability-strip {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 0.45vw;
  margin: -0.25vh 0 0.8vh;
  flex-shrink: 0;
}

.reliability-strip span {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.35vw;
  min-width: 0;
  padding: 0.55vh 0.25vw;
  border: 0.1vh solid rgba(88, 230, 200, 0.15);
  border-radius: 0.55vh;
  background: rgba(17, 91, 88, 0.18);
  color: #9ccfc6;
  font-size: 1.05vh;
  white-space: nowrap;
}

.reliability-strip i {
  width: 0.52vh;
  height: 0.52vh;
  border-radius: 50%;
  background: #48dca6;
  box-shadow: 0 0 0.65vh rgba(72, 220, 166, 0.75);
}

.gw-quick-stats {
  gap: 0.7vh;
  margin: 0 0 0.8vh;
}

.stat-pill {
  padding: 0.85vh 0.8vh;
  border-color: rgba(84, 218, 196, 0.23);
  border-radius: 0.7vh;
  background: linear-gradient(135deg, rgba(8, 55, 65, 0.72), rgba(4, 35, 50, 0.74));
}

.stat-pill:hover {
  background: rgba(20, 105, 101, 0.38);
  border-color: rgba(88, 230, 200, 0.44);
}

.stat-label { color: #78aaa7; }
.stat-value { color: #effffb; }
.stat-unit { color: #6eb7ae; }
.text-yellow { color: #f1d578; }

.sensor-card-group {
  margin-bottom: 0.85vh;
  border: 0.1vh solid rgba(78, 200, 187, 0.2);
  border-radius: 0.75vh;
  background: linear-gradient(135deg, rgba(5, 46, 59, 0.82), rgba(3, 30, 45, 0.72));
  overflow: hidden;
}

.group-header {
  padding: 0.75vh 0.75vw;
  border-bottom-color: rgba(88, 230, 200, 0.18);
  background: linear-gradient(90deg, rgba(31, 134, 125, 0.22), rgba(6, 43, 58, 0.08));
}

.g-name { color: #edfffb; }
.g-model { color: #79a9a5; }

.data-item-pill {
  border: 0.1vh solid rgba(82, 205, 190, 0.12);
  border-radius: 0.55vh;
  background: rgba(2, 25, 38, 0.62);
}

.d-value {
  color: #60e8cf;
  text-shadow: 0 0 0.7vh rgba(88, 230, 200, 0.3);
}

.d-unit { color: #6d9f9b; }

.loading-overlay {
  background: rgba(2, 26, 39, 0.88);
  color: #74e6ce;
}

.spinner {
  border-color: rgba(88, 230, 200, 0.22);
  border-top-color: var(--water-mint);
}

.modal-container {
  border-color: rgba(88, 230, 200, 0.45);
  background: linear-gradient(145deg, rgba(3, 24, 38, 0.98), rgba(4, 51, 57, 0.96));
  box-shadow: 0 0 5vh rgba(29, 178, 151, 0.2);
}

.modal-header {
  border-bottom-color: rgba(88, 230, 200, 0.28);
  background: rgba(41, 149, 132, 0.12);
}

.modal-title,
.section-head,
.cyber-table th,
.data-card-mini .mini-val {
  color: #64e7cc;
}

@media (max-width: 1100px) {
  .side-panel { width: 24vw; }
  .ph-en { display: none; }
  .reliability-strip span { font-size: 0.95vh; }
}


.side-panel {
  display: contents;
  position: static;
}

.station-panel,
.gateway-panel,
.sensor-panel,
.telemetry-panel {
  position: fixed;
  z-index: 42;
  pointer-events: auto;
  flex: none;
}

.station-panel {
  top: 17vh;
  left: 1.2vw;
  width: 18.5vw;
  height: 16.5vh;
}

.gateway-panel {
  top: 17vh;
  right: 1.2vw;
  width: 22.5vw;
  height: 25vh;
}

.sensor-panel {
  left: 1.2vw;
  bottom: 1.4vh;
  width: 25.5vw;
  height: 19.5vh;
}

.telemetry-panel {
  left: 27.2vw;
  right: 1.2vw;
  bottom: 1.4vh;
  width: auto;
  height: 19.5vh;
}

.station-panel,
.gateway-panel {
  border-top-color: rgba(94, 237, 210, 0.7);
  box-shadow:
    0 1.6vh 3.6vh rgba(0, 12, 24, 0.54),
    inset 0 0 3vh rgba(45, 193, 173, 0.05);
}

.station-panel::after,
.gateway-panel::after {
  content: '';
  position: absolute;
  top: 4.6vh;
  bottom: 1.2vh;
  width: 0.12vh;
  background: linear-gradient(transparent, rgba(88, 230, 200, 0.6), transparent);
  pointer-events: none;
}

.station-panel::after { right: 0; }
.gateway-panel::after { left: 0; }

.sensor-panel,
.telemetry-panel {
  border-top-color: rgba(73, 173, 231, 0.58);
  background:
    linear-gradient(180deg, rgba(5, 49, 58, 0.94), rgba(3, 24, 39, 0.97)),
    var(--water-panel);
  box-shadow:
    0 -1.2vh 3.5vh rgba(0, 18, 31, 0.42),
    inset 0 0.12vh 0 rgba(99, 238, 211, 0.26);
}

.sensor-panel::after,
.telemetry-panel::after {
  content: '';
  position: absolute;
  left: 5%;
  right: 5%;
  top: -0.1vh;
  height: 0.15vh;
  background: linear-gradient(90deg, transparent, #5ae8ca, transparent);
  box-shadow: 0 0 1.2vh rgba(79, 224, 197, 0.45);
}

.link-flow-hud {
  position: fixed;
  top: 16.4vh;
  left: 50%;
  z-index: 45;
  width: 45vw;
  height: 6.6vh;
  transform: translateX(-50%);
  display: grid;
  grid-template-columns: 1fr 3.4vw 1fr 3.4vw 1fr;
  align-items: center;
  pointer-events: none;
}

.flow-node {
  position: relative;
  min-width: 0;
  height: 5.7vh;
  display: grid;
  grid-template-columns: 2.6vw 1fr;
  grid-template-rows: 1fr 1fr;
  align-items: center;
  padding: 0.45vh 0.65vw;
  border: 0.1vh solid rgba(76, 195, 190, 0.24);
  border-radius: 0.7vh;
  background: linear-gradient(135deg, rgba(3, 29, 43, 0.88), rgba(5, 65, 67, 0.65));
  box-shadow: 0 0.8vh 2vh rgba(0, 16, 27, 0.38);
  backdrop-filter: blur(0.7vh);
}

.flow-node::before {
  content: '';
  position: absolute;
  left: 0;
  top: 18%;
  bottom: 18%;
  width: 0.18vh;
  background: #4fcfb8;
  box-shadow: 0 0 0.8vh rgba(79, 207, 184, 0.65);
}

.flow-node b {
  grid-row: 1 / 3;
  align-self: center;
  color: rgba(82, 226, 199, 0.38);
  font: 700 2.1vh/1 'Consolas', monospace;
}

.flow-node span {
  align-self: end;
  color: #e7fff9;
  font-size: 1.35vh;
  font-weight: 700;
  letter-spacing: 0.12em;
}

.flow-node small {
  align-self: start;
  margin-top: 0.15vh;
  overflow: hidden;
  color: #6eaaa4;
  font: 0.9vh/1 'Consolas', monospace;
  white-space: nowrap;
  text-overflow: ellipsis;
}

.flow-node.active {
  border-color: rgba(88, 230, 200, 0.55);
  background: linear-gradient(135deg, rgba(6, 50, 59, 0.96), rgba(12, 101, 91, 0.74));
  box-shadow: 0 0 2.4vh rgba(54, 208, 179, 0.2);
}

.flow-node.active b { color: #63e9cd; }

.flow-link {
  position: relative;
  height: 0.12vh;
  overflow: visible;
  background: linear-gradient(90deg, rgba(82, 224, 198, 0.18), rgba(82, 224, 198, 0.7), rgba(82, 224, 198, 0.18));
}

.flow-link::after {
  content: '';
  position: absolute;
  right: 0;
  top: 50%;
  width: 0.55vh;
  height: 0.55vh;
  transform: translateY(-50%) rotate(45deg);
  border-top: 0.12vh solid #66e5cd;
  border-right: 0.12vh solid #66e5cd;
}

.flow-link em {
  position: absolute;
  top: 50%;
  width: 0.55vh;
  height: 0.55vh;
  transform: translateY(-50%);
  border-radius: 50%;
  background: #72efd8;
  box-shadow: 0 0 0.8vh #72efd8;
  animation: dataFlow 2.4s linear infinite;
}

@keyframes dataFlow {
  from { left: 0; opacity: 0; }
  15%, 85% { opacity: 1; }
  to { left: calc(100% - 0.55vh); opacity: 0; }
}

.sensor-body,
.telemetry-body {
  min-height: 0;
}

.sensor-panel .sensor-info-box {
  height: 100%;
  padding-right: 0.25vw;
}

.sensor-panel .info-list-container {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 0.65vh 0.55vw;
  align-content: start;
}

.sensor-panel .info-list-item {
  min-width: 0;
  margin: 0;
  min-height: 2.9vh;
  padding: 0.55vh 0.65vw;
  display: flex;
  align-items: center;
}

.sensor-panel .item-header {
  width: 100%;
}

.telemetry-panel .reliability-strip {
  position: absolute;
  top: 1.25vh;
  right: 4.5vw;
  width: 27vw;
  margin: 0;
}

.telemetry-panel .tech-separator {
  margin-bottom: 0.65vh;
}

.telemetry-body {
  display: grid !important;
  grid-template-columns: 14vw minmax(0, 1fr);
  grid-template-rows: minmax(0, 1fr);
  gap: 0.8vw;
  overflow: hidden !important;
}

.telemetry-panel .gw-quick-stats {
  display: grid;
  grid-template-columns: 1fr;
  grid-template-rows: repeat(2, minmax(0, 1fr));
  gap: 0.65vh;
  min-height: 0;
  margin: 0;
}

.telemetry-panel .stat-pill {
  min-width: 0;
  padding: 0.65vh 0.65vw;
}

.telemetry-panel .stat-icon {
  width: 2.4vh;
  height: 2.4vh;
}

.telemetry-panel .stat-label { font-size: 1.05vh; }
.telemetry-panel .stat-value { font-size: 1.85vh; }

.telemetry-panel .data-box {
  height: 100%;
  min-width: 0;
  margin: 0;
  padding-right: 0.25vw;
  overflow-y: auto;
}

.telemetry-panel .sensor-list {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 0.65vh 0.65vw;
  align-content: start;
}

.telemetry-panel .sensor-card-group {
  min-width: 0;
  margin: 0;
}

.telemetry-panel .group-header {
  padding: 0.48vh 0.48vw;
}

.telemetry-panel .group-items {
  padding: 0.42vh 0.45vw;
}

.telemetry-panel .data-item-pill {
  min-height: 3vh;
  padding: 0.38vh 0.4vw;
}

@media (max-width: 1100px) {
  .station-panel { width: 20vw; }
  .gateway-panel { width: 24vw; }
  .link-flow-hud { width: 47vw; }
  .sensor-panel { width: 29vw; }
  .telemetry-panel { left: 30.8vw; }
  .telemetry-panel .reliability-strip { width: 25vw; }
}
</style>
