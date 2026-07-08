<template>
  <div class="home-page">
    <section class="project-hero">
      <div class="hero-inner">
        <div class="hero-content">
          <div class="project-type">水利现代化边缘监测项目</div>
          <h1>基于 UniKnect Pro 的<br>高可靠水利监测系统</h1>
          <p>面向野外弱网、供电波动和多源传感接入场景，构建集现场采集、边缘处理、本地缓存与云端监测于一体的水利数据链路。</p>
          <div class="hero-actions">
            <button class="screen-button" @click="enterFullScreen">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M8 3H5a2 2 0 0 0-2 2v3M16 3h3a2 2 0 0 1 2 2v3M8 21H5a2 2 0 0 1-2-2v-3M16 21h3a2 2 0 0 0 2-2v-3"/><path d="m10 8 6 4-6 4z"/></svg>
              进入可视化大屏
            </button>
            <span class="running-state"><i></i>系统运行正常</span>
          </div>
        </div>

        <div class="system-overview">
          <div class="overview-title">系统数据链路</div>
          <div class="overview-flow">
            <div class="flow-item">
              <div class="flow-icon">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M12 20v-8M8 15a6 6 0 0 1 8 0M5 12a10 10 0 0 1 14 0"/><circle cx="12" cy="7" r="2"/></svg>
              </div>
              <strong>现场感知</strong><span>六类监测参数</span>
            </div>
            <div class="flow-arrow">→</div>
            <div class="flow-item main-node">
              <div class="flow-icon">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><rect x="3" y="4" width="18" height="16" rx="2"/><path d="M7 8h10M7 12h6M7 16h8"/></svg>
              </div>
              <strong>边缘网关</strong><span>UniKnect Pro</span>
            </div>
            <div class="flow-arrow">→</div>
            <div class="flow-item">
              <div class="flow-icon">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M18 19H7a5 5 0 1 1 1.5-9.8A6 6 0 0 1 20 11a4 4 0 0 1-2 8Z"/></svg>
              </div>
              <strong>云端平台</strong><span>OneNET / MQTT</span>
            </div>
          </div>
          <div class="overview-notes">
            <span>LoRa 星型轮询</span><span>边缘去噪融合</span><span>SD 卡断点缓存</span><span>UPS 供电保障</span>
          </div>
        </div>
      </div>
    </section>

    <main class="content-area">
      <section class="summary-row">
        <div class="summary-card"><span>监测站点</span><strong>{{ summary.stationCount ?? '--' }}</strong><small>个</small></div>
        <div class="summary-card"><span>在线网关</span><strong>{{ summary.onlineGatewayCount ?? '--' }}</strong><small>台</small></div>
        <div class="summary-card"><span>传感设备</span><strong>{{ summary.sensorCount ?? '--' }}</strong><small>个</small></div>
        <div class="summary-card"><span>数据上报周期</span><strong>{{ summary.reportPeriod ?? '--' }}</strong><small>分钟</small></div>
        <div class="summary-card"><span>历史数据</span><strong>{{ summary.historyDays ?? '--' }}</strong><small>天</small></div>
      </section>

      <section class="main-grid">
        <div class="section-card capability-panel">
          <div class="section-heading"><div><h2>系统核心能力</h2><p>围绕数据可靠性设计的端、边、云协同架构</p></div></div>
          <div class="capability-list">
            <article>
              <span class="number">01</span><div><h3>多维感知</h3><p>接入水温、水流量、雨量、温度、湿度和光照强度数据，按统一周期完成采集。</p></div>
            </article>
            <article>
              <span class="number">02</span><div><h3>边缘处理</h3><p>通过 FreeRTOS 完成任务解耦，在网关侧进行滤波、时间对齐和异常值抑制。</p></div>
            </article>
            <article>
              <span class="number">03</span><div><h3>弱网补发</h3><p>链路异常时将数据写入 SD 卡，网络恢复后按时间顺序补发历史记录。</p></div>
            </article>
            <article>
              <span class="number">04</span><div><h3>供电保障</h3><p>UPS 模块在外部供电异常时维持主控、通信和缓存链路持续运行。</p></div>
            </article>
          </div>
        </div>

        <aside class="section-card parameter-panel">
          <div class="section-heading"><div><h2>运行概况</h2><p>当前演示平台配置</p></div></div>
          <dl class="parameter-list">
            <div><dt>核心开发平台</dt><dd>UniKnect Kit GEN-1 Pro</dd></div>
            <div><dt>边缘调度系统</dt><dd>FreeRTOS</dd></div>
            <div><dt>近端通信方式</dt><dd>LoRa 星型轮询</dd></div>
            <div><dt>远程上报方式</dt><dd>4G / MQTT</dd></div>
            <div><dt>本地数据存储</dt><dd>SD 卡影子缓存</dd></div>
            <div><dt>云端接入平台</dt><dd>OneNET</dd></div>
          </dl>
        </aside>
      </section>

      <section class="sensor-section">
        <div class="section-heading inline"><div><h2>监测参数</h2><p>每个网关按15分钟周期上报以下数据</p></div></div>
        <div class="sensor-list">
          <span>水温</span><span>水流量</span><span>雨量</span><span>温度</span><span>湿度</span><span>光照强度</span>
        </div>
      </section>
    </main>

    <Teleport to="body" :disabled="!isFullScreen">
      <div v-if="isFullScreen" class="fullscreen-stage">
        <div class="exit-control"><button @click="exitFullScreen" class="exit-btn"><span>×</span>退出大屏</button></div>
        <BigScreenTop class="layer-top" />
        <BigScreenData class="layer-data" />
        <BigScreenMap class="layer-map" />
      </div>
    </Teleport>
  </div>
</template>

<script setup>
import { ref, onDeactivated } from 'vue'
import BigScreenTop from '@/views/bigscreen/BigScreenTop.vue'
import BigScreenMap from '@/views/bigscreen/BigScreenMap.vue'
import BigScreenData from '@/views/bigscreen/BigScreenData.vue'

const isFullScreen = ref(false)
defineProps({
  summary: {
    type: Object,
    default: () => ({})
  }
})

const enterFullScreen = () => {
  isFullScreen.value = true
  if (document.documentElement.requestFullscreen) document.documentElement.requestFullscreen().catch(err => console.warn(err))
}

const exitFullScreen = () => {
  isFullScreen.value = false
  if (document.exitFullscreen && document.fullscreenElement) document.exitFullscreen()
}

onDeactivated(() => { if (isFullScreen.value) exitFullScreen() })
</script>

<style scoped>
.home-page{min-height:calc(100vh - 84px);background:#f3f6f9;color:#273444;font-family:"Microsoft YaHei","Segoe UI",sans-serif}.project-hero{background:#123b5d;position:relative;overflow:hidden}.project-hero:after{content:"";position:absolute;inset:0;background-image:linear-gradient(rgba(255,255,255,.025) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.025) 1px,transparent 1px);background-size:48px 48px;pointer-events:none}.hero-inner{position:relative;z-index:1;width:min(1380px,92%);min-height:330px;margin:0 auto;display:grid;grid-template-columns:1.05fr .95fr;gap:60px;align-items:center;padding:38px 0}.project-type{font-size:14px;color:#86bedc;letter-spacing:2px;margin-bottom:14px}.hero-content h1{margin:0 0 17px;color:#fff;font-size:42px;line-height:1.3;font-weight:600;letter-spacing:1px}.hero-content p{max-width:700px;margin:0;color:#b2cad8;font-size:15px;line-height:1.85}.hero-actions{display:flex;align-items:center;gap:22px;margin-top:25px}.screen-button{height:46px;padding:0 22px;border:1px solid #5db8d8;border-radius:3px;background:#fff;color:#17496a;font-size:14px;font-weight:600;display:flex;align-items:center;gap:9px;cursor:pointer;transition:.2s}.screen-button svg{width:20px}.screen-button:hover{background:#e9f7fc;transform:translateY(-1px)}.running-state{display:flex;align-items:center;gap:8px;color:#b7d4df;font-size:12px}.running-state i{width:7px;height:7px;border-radius:50%;background:#4bd29b}.system-overview{border:1px solid rgba(182,220,235,.24);background:rgba(8,42,66,.46);padding:20px 22px}.overview-title{padding-bottom:13px;border-bottom:1px solid rgba(190,221,234,.16);color:#d8eaf1;font-size:14px}.overview-flow{display:flex;align-items:center;justify-content:space-between;padding:26px 4px 22px}.flow-item{text-align:center;width:125px}.flow-icon{width:52px;height:52px;margin:0 auto 10px;border-radius:50%;border:1px solid rgba(145,205,226,.42);display:grid;place-items:center;color:#9dd8ea;background:rgba(106,184,211,.08)}.flow-icon svg{width:27px}.flow-item strong,.flow-item span{display:block}.flow-item strong{color:#edf8fb;font-size:13px}.flow-item span{margin-top:5px;color:#84aebe;font-size:10px}.flow-item.main-node .flow-icon{background:#2a7da2;border-color:#62b2cf;color:#fff}.flow-arrow{color:#6f9aae;font-size:20px}.overview-notes{display:grid;grid-template-columns:repeat(4,1fr);gap:6px}.overview-notes span{padding:7px 3px;background:rgba(154,204,219,.07);color:#93b9c6;font-size:10px;text-align:center}.content-area{width:min(1380px,92%);margin:0 auto;padding:22px 0 35px}.summary-row{display:grid;grid-template-columns:repeat(5,1fr);gap:12px;margin-bottom:18px}.summary-card{height:82px;padding:13px 18px;background:#fff;border:1px solid #e2e8ee;border-top:3px solid #3f8fb4;box-shadow:0 2px 7px rgba(31,60,79,.04)}.summary-card span{display:block;color:#7b8792;font-size:12px}.summary-card strong{display:inline-block;margin-top:8px;color:#234b66;font:600 25px/1 "Segoe UI"}.summary-card small{margin-left:5px;color:#8a969f}.main-grid{display:grid;grid-template-columns:minmax(0,1.75fr) minmax(320px,.75fr);gap:16px}.section-card,.sensor-section{background:#fff;border:1px solid #e1e7ec;box-shadow:0 2px 8px rgba(29,56,73,.035)}.section-card{padding:20px 22px}.section-heading{display:flex;justify-content:space-between;align-items:flex-start;padding-bottom:13px;border-bottom:1px solid #edf0f3}.section-heading h2{margin:0;color:#2e4657;font-size:17px;font-weight:600}.section-heading p{margin:5px 0 0;color:#98a3ab;font-size:11px}.capability-list{display:grid;grid-template-columns:repeat(2,1fr);gap:0}.capability-list article{display:flex;gap:15px;padding:19px 18px 17px 0}.capability-list article:nth-child(odd){border-right:1px solid #edf0f3}.capability-list article:nth-child(even){padding-left:20px}.capability-list article:nth-child(-n+2){border-bottom:1px solid #edf0f3}.number{flex:0 0 34px;height:27px;border-left:3px solid #3e91b4;color:#3e91b4;font:600 13px/27px "Segoe UI";text-align:center;background:#eef7fa}.capability-list h3{margin:1px 0 6px;color:#334e60;font-size:14px}.capability-list p{margin:0;color:#7d8e99;font-size:11px;line-height:1.65}.parameter-list{margin:4px 0 0}.parameter-list>div{display:flex;justify-content:space-between;gap:20px;padding:13px 2px;border-bottom:1px solid #eef1f3}.parameter-list>div:last-child{border-bottom:0}.parameter-list dt{color:#89959e;font-size:11px}.parameter-list dd{margin:0;color:#3d596b;font-size:11px;text-align:right}.sensor-section{display:flex;align-items:center;justify-content:space-between;margin-top:16px;padding:17px 22px}.section-heading.inline{padding:0;border:0;flex:0 0 auto}.sensor-list{display:flex;gap:9px;flex-wrap:wrap;justify-content:flex-end}.sensor-list span{min-width:76px;padding:8px 15px;border:1px solid #d9e8ed;border-radius:2px;background:#f4fafb;color:#39728a;font-size:11px;text-align:center}.fullscreen-stage{position:fixed;inset:0;background:#031724;z-index:9999}.exit-control{position:absolute;top:.5vh;right:1vw;z-index:200}.exit-btn{padding:.7vh 1.5vw;border:.15vh solid #38d6d2;border-radius:4vh;color:#fff;background:rgba(2,20,32,.88);font-size:1.3vh;font-weight:bold;cursor:pointer;box-shadow:0 0 1.5vh rgba(34,211,238,.45)}.exit-btn span{margin-right:6px;color:#64e5dd}.layer-top{position:absolute;top:0;left:0;width:100%;height:9vh;z-index:100}.layer-data{position:absolute;top:9vh;left:0;width:100%;height:91vh;z-index:50;pointer-events:none}.layer-map{position:absolute;inset:0;width:100%;height:100%;z-index:1}:deep(.contenter .left),:deep(.contenter .right){pointer-events:auto!important}@media(max-width:1100px){.hero-inner{grid-template-columns:1fr;gap:25px;padding:32px 0}.main-grid{grid-template-columns:1fr}.summary-row{grid-template-columns:repeat(3,1fr)}}@media(max-width:700px){.hero-content h1{font-size:30px}.system-overview{display:none}.summary-row{grid-template-columns:repeat(2,1fr)}.capability-list{grid-template-columns:1fr}.capability-list article{border-right:0!important;border-bottom:1px solid #edf0f3!important;padding:16px 0!important}.sensor-section{display:block}.sensor-list{justify-content:flex-start;margin-top:15px}}
</style>

<style scoped>

.project-hero::before {
  content: "";
  position: absolute;
  left: -10%;
  right: -10%;
  bottom: -72px;
  height: 150px;
  border-radius: 50%;
  border-top: 1px solid rgba(143, 207, 230, .14);
  box-shadow: 0 -22px 55px rgba(89, 177, 210, .045);
  animation: waterDrift 9s ease-in-out infinite alternate;
}

.running-state i {
  animation: statePulse 2s ease-in-out infinite;
}

.flow-item.main-node .flow-icon {
  animation: nodePulse 3s ease-in-out infinite;
}

.flow-arrow {
  animation: arrowFlow 1.8s ease-in-out infinite;
}

.flow-arrow:nth-of-type(4) {
  animation-delay: .45s;
}

.summary-card,
.capability-list article,
.sensor-list span {
  transition: transform .22s ease, border-color .22s ease, box-shadow .22s ease, background-color .22s ease;
}

.summary-card:hover {
  transform: translateY(-3px);
  border-color: #b8d7e4;
  box-shadow: 0 8px 18px rgba(35, 83, 108, .09);
}

.capability-list article:hover {
  background: #f8fbfc;
}

.sensor-list span:hover {
  transform: translateY(-2px);
  border-color: #82b9cb;
  background: #eaf6f9;
}

.screen-button svg {
  transition: transform .22s ease;
}

.screen-button:hover svg {
  transform: scale(1.08);
}

@keyframes statePulse {
  0%, 100% { opacity: 1; box-shadow: 0 0 0 0 rgba(75, 210, 155, .35); }
  50% { opacity: .72; box-shadow: 0 0 0 5px rgba(75, 210, 155, 0); }
}

@keyframes nodePulse {
  0%, 100% { box-shadow: 0 0 0 0 rgba(98, 178, 207, 0); }
  50% { box-shadow: 0 0 0 6px rgba(98, 178, 207, .10); }
}

@keyframes arrowFlow {
  0%, 100% { color: #6f9aae; transform: translateX(0); opacity: .65; }
  50% { color: #b0dbe8; transform: translateX(4px); opacity: 1; }
}

@keyframes waterDrift {
  from { transform: translateX(-1.5%) scaleX(.98); }
  to { transform: translateX(1.5%) scaleX(1.02); }
}

@media (prefers-reduced-motion: reduce) {
  .project-hero::before,
  .running-state i,
  .flow-item.main-node .flow-icon,
  .flow-arrow { animation: none; }
}
</style>
