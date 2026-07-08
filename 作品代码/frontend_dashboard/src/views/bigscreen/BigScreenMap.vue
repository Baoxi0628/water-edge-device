<script setup>
import axios from "axios";
import { onMounted } from "vue";
import { listAllStation } from "@/api/aulibrain/station";
import stationIcon from "@/assets/bigscreen/stationIcon.png";

let viewer = null;
const ENTITY_TYPES = {
  STATION: 'station',
};
const ENTITY_ICONS = {
  [ENTITY_TYPES.STATION]: stationIcon,
};
const pick = (obj, keys, def = null) =>
  keys.reduce((acc, k) => (acc ?? obj?.[k] ?? null), null) ?? def;

onMounted(() => {
  Cesium.Ion.defaultAccessToken = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJqdGkiOiI4ZDkwYTI0Yy0wMzQ3LTRkOTMtYjY4Yy1hZThkNGY1NWQxOGYiLCJpZCI6Mjk3NTQ5LCJpYXQiOjE3NDU3MzgyNDF9.-vlSLfXglW9kQAd9nDBfhO2V3qgcGUYWsc0Y6lhZyrU";
  viewer = new Cesium.Viewer("cesiumContainer", {
    timeline: false,
    animation: false,
    geocoder: false,
    homeButton: false,
    sceneModePicker: false,
    baseLayerPicker: false,
    navigationHelpButton: false,
    fullscreenButton: false,
    infoBox: false,
    selectionIndicator: false,
    imageryProvider: new Cesium.UrlTemplateImageryProvider({
      url: "http://webst01.is.autonavi.com/appmaptile?style=6&x={x}&y={y}&z={z}",
      minimumLevel: 1,
      maximumLevel: 18,
    }),
  });
  viewer.cesiumWidget.creditContainer.style.display = "none";
  var imaglyser = new Cesium.ImageryLayer(
    new Cesium.UrlTemplateImageryProvider({
      url: "http://webst01.is.autonavi.com/appmaptile?style=8&x={x}&y={y}&z={z}",
      minimumLevel: 1,
      maximumLevel: 18,
    })
  );
  viewer.imageryLayers.add(imaglyser);
  const position = Cesium.Cartesian3.fromDegrees(104.06, 36.67, 5500000);
  viewer.camera.flyTo({
    destination: position,
    orientation: {
      heading: Cesium.Math.toRadians(0),
      pitch: Cesium.Math.toRadians(-90),
      roll: Cesium.Math.toRadians(0),
    },
    duration: 2.4,
  });
  viewer.cesiumWidget.screenSpaceEventHandler.removeInputAction(
    Cesium.ScreenSpaceEventType.LEFT_DOUBLE_CLICK
  );
  const handler = new Cesium.ScreenSpaceEventHandler(viewer.scene.canvas);
  handler.setInputAction(function (movement) {
    const pickObj = viewer.scene.pick(movement.position);
    if (Cesium.defined(pickObj) && Cesium.defined(pickObj.id)) {
      const targetEntity = pickObj.id;
      if (targetEntity instanceof Cesium.Entity) {
        viewer.flyTo(targetEntity, {
          offset: new Cesium.HeadingPitchRange(
            Cesium.Math.toRadians(0.0),
            Cesium.Math.toRadians(-45.0),
            5000
          ),
          duration: 1.5,
        });

      }
    }
  }, Cesium.ScreenSpaceEventType.LEFT_CLICK);
  loadStationEntities();
});
async function loadStationEntities() {
  try {
    const res = await listAllStation();
    const stations = res.rows || []; 
    
    stations.forEach(station => {
      const lon = parseFloat(station.sLongitude);
      const lat = parseFloat(station.sLatitude);
      
      if (!isNaN(lon) && !isNaN(lat)) {
        addEntity(station, lon, lat, ENTITY_TYPES.STATION);
      }
    });
  } catch (error) {
    console.error("加载监测站点地图数据失败:", error);
  }
}
function addEntity(data, lon, lat, type) {
  return viewer.entities.add({
    position: Cesium.Cartesian3.fromDegrees(lon, lat, 3),
    billboard: {
      image: ENTITY_ICONS[type],
      scale: 0.15,
      verticalOrigin: Cesium.VerticalOrigin.BOTTOM
    },
    properties: {
      type,
      id: data.stationId,
      name: data.stationName,
      location: data.stationLoc,
      data: data
    }
  });
}
const toHome = () => {
  if (!viewer) return;
  viewer.camera.flyTo({
    destination: Cesium.Cartesian3.fromDegrees(104.06, 36.67, 5500000),
    orientation: {
      heading: Cesium.Math.toRadians(0),
      pitch: Cesium.Math.toRadians(-90),
      roll: Cesium.Math.toRadians(0),
    },
    duration: 2.0,
  });
};
</script>

<template>
  <div class="smap">
    <div class="CesiumMap_container">
      <div id="cesiumContainer"></div>

      <div class="bottom-controls">
        <button class="cyber-btn" @click="toHome()">
          <span class="icon">⌂</span>
          <span class="text">复位视角 / RESET</span>
        </button>
      </div>
    </div>
  </div>
</template>

<style scoped>

.smap {
  z-index: 0;
  position: absolute;
  top: 0;
  left: 0;
  width: 100vw;
  height: 100vh;
  overflow: hidden;
}

.CesiumMap_container {
  width: 100%;
  height: 100%;
  position: relative;
}

.CesiumMap_container::before,
.CesiumMap_container::after {
  content: '';
  position: absolute;
  inset: 0;
  pointer-events: none;
  z-index: 2;
}

.CesiumMap_container::before {
  background:
    linear-gradient(90deg, rgba(2, 20, 34, 0.68) 0%, rgba(2, 20, 34, 0.05) 28%, rgba(2, 20, 34, 0.05) 72%, rgba(2, 20, 34, 0.68) 100%),
    linear-gradient(180deg, rgba(3, 30, 43, 0.4) 0%, transparent 30%, rgba(0, 20, 32, 0.22) 100%);
}

.CesiumMap_container::after {
  box-shadow: inset 0 0 12vh rgba(0, 25, 37, 0.72);
  background: radial-gradient(circle at 50% 48%, transparent 40%, rgba(0, 27, 39, 0.2) 100%);
}

#cesiumContainer {
  width: 100%;
  height: 100%;
  filter: saturate(0.72) brightness(0.76) contrast(1.08);
}


.bottom-controls {
  position: absolute;
  bottom: 23vh;
  left: 50%;
  transform: translateX(-50%);
  z-index: 10;
  display: flex;
  justify-content: center;
  align-items: center;
  pointer-events: auto; 
}


.cyber-btn {
  background: linear-gradient(135deg, rgba(4, 44, 55, 0.92), rgba(5, 65, 66, 0.88));
  border: 0.1vh solid rgba(86, 231, 202, 0.55);
  color: #8ef2dd;
  padding: 1vh 2vw;
  font-size: 1.4vh;
  font-family: 'Segoe UI', sans-serif;
  font-weight: bold;
  border-radius: 2vh;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 0.8vw;
  transition: all 0.3s ease;
  backdrop-filter: blur(5px);
  box-shadow: 0 0.8vh 2.4vh rgba(0, 18, 28, 0.5), inset 0 0 1.2vh rgba(68, 217, 189, 0.08);
  outline: none;
}

.cyber-btn .icon {
  font-size: 1.8vh;
}


.cyber-btn:hover {
  background: rgba(24, 128, 119, 0.78);
  box-shadow: 0 0 2vh rgba(68, 224, 193, 0.4);
  border-color: #61e6ca;
  transform: translateY(-0.3vh);
  text-shadow: 0 0 0.5vh rgba(87, 231, 203, 0.65);
}


.cyber-btn:active {
  transform: translateY(0);
  box-shadow: 0 0 0.5vh rgba(34, 211, 238, 0.4);
}
</style>
