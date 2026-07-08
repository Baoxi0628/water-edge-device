<script setup>
import { ref, onMounted, onUnmounted } from 'vue';
import bgImg from '@/assets/bigscreen/head_bg2.png';
const dateStr = ref('');
const timeStr = ref('');
let timer = null;

const updateTime = () => {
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
};

onMounted(() => {
  updateTime();
  timer = setInterval(updateTime, 1000);
});

onUnmounted(() => {
  if (timer) clearInterval(timer);
});
</script>

<template>
  <div class="big-top">
    <div class="bg-layer" :style="{ backgroundImage: `url(${bgImg})` }"></div>
    <div class="water-flow flow-one"></div>
    <div class="water-flow flow-two"></div>
    
    <div class="header-date">
      <div class="date-row">{{ dateStr }}</div>
      <div class="time-row">{{ timeStr }}</div>
    </div>

    <div class="title-cluster">
      <div class="project-kicker"><span></span> UNIKNECT PRO · WATER INTELLIGENCE</div>
      <div class="center-title" data-text="UniKnect Pro 高可靠智慧水利监测系统">UniKnect Pro 高可靠智慧水利监测系统</div>
      <div class="center-subtitle">多维异构感知 · 边缘去噪融合 · 弱网数据零丢失</div>
    </div>

    <div class="header-status">
      <span class="status-dot"></span>
      <span>端 · 边 · 云链路在线</span>
    </div>
  </div>
</template>

<style scoped>
.big-top {
  z-index: 10;
  height: 15vh;  
  width: 100%;
  position: relative;
  
  
  background:
    radial-gradient(circle at 50% -60%, rgba(41, 217, 177, 0.38), transparent 60%),
    linear-gradient(to bottom, rgba(2, 22, 38, 0.98) 0%, rgba(3, 37, 51, 0.88) 55%, rgba(2, 17, 30, 0) 100%);
  
  
  box-shadow: inset 0 0.15vh 0 rgba(105, 255, 221, 0.5);

  
  display: flex;
  justify-content: center;
  align-items: center;
}


.bg-layer {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%; 
  z-index: 0;
  
  background-position: center center; 
  background-size: 100% 100%;        
  background-repeat: no-repeat;
  
  
  mix-blend-mode: screen;
  opacity: 0.24;
  filter: hue-rotate(35deg) saturate(0.75);
}

.water-flow {
  position: absolute;
  left: 50%;
  width: 55vw;
  height: 7vh;
  transform: translateX(-50%);
  border-top: 0.1vh solid rgba(85, 235, 207, 0.32);
  border-radius: 50%;
  pointer-events: none;
}

.flow-one { bottom: 1.5vh; }
.flow-two { bottom: 0.4vh; width: 42vw; opacity: 0.55; }


.header-date {
  position: absolute;
  left: 1.5vw;        
  top: 2.2vh;
  z-index: 20;      
  display: flex;
  flex-direction: column;
  gap: 1vh;       
  text-align: left;
}

.date-row {
  font-family: 'Consolas', 'Microsoft YaHei', sans-serif;
  font-size: 2.3vh; 
  color: #e8fff9;
  font-weight: bold;
  letter-spacing: 0.14vw;
  text-shadow: 0 0 10px rgba(78, 231, 201, 0.35);
  line-height: 1;
}

.time-row {
  font-family: 'Consolas', monospace;
  font-size: 1.9vh; 
  color: #4ee7c9;
  font-weight: bold;
  letter-spacing: 0.2vw;
  text-shadow: 0 0 8px rgba(78, 231, 201, 0.5);
  line-height: 1;
}


.title-cluster {
  position: relative;
  z-index: 2;
  display: flex;
  flex-direction: column;
  align-items: center;
  margin-top: -1vh;
}

.project-kicker {
  display: flex;
  align-items: center;
  gap: 0.55vw;
  margin-bottom: 0.35vh;
  color: #69ead1;
  font-size: 1.05vh;
  font-family: 'Consolas', monospace;
  letter-spacing: 0.22em;
}

.project-kicker span {
  width: 0.55vh;
  height: 0.55vh;
  border-radius: 50%;
  background: #58e6c8;
  box-shadow: 0 0 1vh #58e6c8;
}

.center-title {
  font-size: 3.5vh;
  font-weight: 900;
  font-family: 'YouSheBiaoTiHei', 'Microsoft YaHei', sans-serif;
  color: #f1fffc;
  
  
  letter-spacing: 0.12em;
  margin-left: 0.12em;
  
  
  text-shadow: 
    0 5px 10px rgba(0, 0, 0, 0.8),
    0 0 15px rgba(74, 231, 201, 0.42),
    0 0 30px rgba(36, 185, 188, 0.22);
    
  position: relative;
  z-index: 2;
}

.center-subtitle {
  margin-top: 0.6vh;
  color: rgba(187, 234, 226, 0.72);
  font-size: 1.15vh;
  letter-spacing: 0.32em;
}

.header-status {
  position: absolute;
  right: 1.6vw;
  top: 2.1vh;
  z-index: 20;
  display: flex;
  align-items: center;
  gap: 0.55vw;
  padding: 0.55vh 0.8vw;
  border: 0.1vh solid rgba(80, 226, 194, 0.28);
  border-radius: 1.6vh;
  background: rgba(5, 42, 50, 0.55);
  color: #b9eee3;
  font-size: 1.15vh;
  letter-spacing: 0.08em;
}

.status-dot {
  width: 0.65vh;
  height: 0.65vh;
  border-radius: 50%;
  background: #42e6a4;
  box-shadow: 0 0 0.9vh #42e6a4;
}


.center-title::after {
  content: attr(data-text);
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  color: transparent;
  -webkit-text-stroke: 1px rgba(255, 255, 255, 0.2);
  z-index: -1;
  filter: blur(3px);
}
</style>
