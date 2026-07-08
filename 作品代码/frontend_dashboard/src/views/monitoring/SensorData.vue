<template>
  <div class="app-container">

    <div class="filter-container-column">

      <div class="filter-row top-row">
        <div class="filter-item narrow-flex-item device-wrapper">
          <span class="filter-label">
            所属部门
            <i v-if="deviceOptionsLoading" class="el-icon-loading" style="color: #409EFF; margin-left: 4px;"></i>
          </span>
          <el-button type="primary" plain class="full-width-input dept-select-btn" 
            :disabled="deviceOptionsLoading" @click="deptDialogOpen = true">
            <i class="el-icon-office-building" style="margin-right: 5px; flex-shrink: 0;"></i>
            <span class="dept-name-text" 
                  :style="selectedDeptName ? 'font-weight: bold;' : 'opacity: 0.8;'" 
                  :title="selectedDeptName">
              {{ selectedDeptName || '点击选择部门' }}
            </span>
          </el-button>
        </div>

        <div class="filter-item narrow-flex-item device-wrapper">
          <span class="filter-label">监测站点</span>
          <el-select v-model="selectedStation" placeholder="请先选择部门" clearable filterable
            class="full-width-input custom-cursor-select" @change="handleStationChange"
            :disabled="!selectedDept || availableStations.length === 0">
            <el-option v-for="item in availableStations" :key="item.stationId" :label="item.stationName"
              :value="item.stationId" />
          </el-select>
        </div>

        <div class="filter-item narrow-flex-item device-wrapper">
          <span class="filter-label">网关设备</span>
          <el-select v-model="selectedGateway" placeholder="请先选择站点" clearable filterable
            class="full-width-input custom-cursor-select"
            :disabled="!selectedStation || availableGateways.length === 0">
            <el-option v-for="item in availableGateways" :key="item.gatewayId" :label="item.gatewayName"
              :value="item.gatewayName" />
          </el-select>
        </div>

        <div class="filter-item flex-item" style="flex: 2; min-width: 600px;">
          <span class="filter-label">日期</span>
          <div style="display: flex; align-items: center;">
            <el-date-picker v-model="startDate" type="datetime" placeholder="开始日期" value-format="YYYY-MM-DD HH:mm:ss" style="width: 190px;"></el-date-picker>
            <span style="margin: 0 10px; color: #909399;">至</span>
            <el-date-picker v-model="endDate" type="datetime" placeholder="结束日期" value-format="YYYY-MM-DD HH:mm:ss" style="width: 190px;"></el-date-picker>
            
            <el-button type="primary" icon="el-icon-search" @click="handleManualQuery" style="margin-left: 15px;">查询数据</el-button>

            <el-divider direction="vertical" style="margin: 0 15px;"></el-divider>
            <span style="font-size: 13px; color: #606266; margin-right: 5px;">近</span>
            <el-input-number v-model="customRangeDays" :min="1" :max="365" :step="1" size="small" controls-position="right" style="width: 90px;"></el-input-number>
            <span style="font-size: 13px; color: #606266; margin-left: 5px; margin-right: 10px;">天</span>
            <el-button type="success" plain size="small" icon="el-icon-time" @click="applyQuickDaysAndQuery">快捷查询</el-button>
          </div>
        </div>

      </div>

      <div class="filter-row bottom-row">

        <div class="action-group">
          <el-button type="warning" icon="el-icon-refresh" class="large-btn" @click="handleSyncData"
            :disabled="!canShowContent">同步数据</el-button>

          <el-button type="success" icon="el-icon-download" class="large-btn" @click="handleExport"
            v-hasPermi="['aulibrain:sensordata:export']"
            :disabled="!selectedGateway">导出数据</el-button>
        </div>

        <div class="view-group">
          <el-button type="primary" plain icon="el-icon-data-line" class="large-btn" @click="openYAxisConfig"
            :disabled="dynamicColumns.length === 0">多坐标系配置</el-button>
          <el-popover placement="bottom-end" trigger="click" width="580" popper-class="column-popper">
            <template #reference>
              <el-button type="primary" plain icon="el-icon-s-operation" class="large-btn" :loading="chartLoading">
                {{ loading ? '解析中...' : '显示参数' }}
                <i v-if="!loading" class="el-icon-arrow-down el-icon--right"></i>
              </el-button>
            </template>

            <div class="column-checkbox-wrapper stylish-popover">
              <div class="popover-header">
                <div class="header-left">
                  <span class="header-title">展示参数</span>
                  <span class="header-desc">请勾选需要查看的数据项，拖动手柄可调整列顺序</span>
                </div>
                <el-button type="text" size="small" :disabled="loading || dynamicColumns.length === 0"
                  @click="isColumnCheckAll = !isColumnCheckAll; handleColumnCheckAllChange(isColumnCheckAll)">
                  {{ isColumnCheckAll ? '取消全选' : '一键全选' }}
                </el-button>
              </div>

              <div class="popover-body">
                <el-checkbox-group v-model="visibleColumnProps" @change="handleColumnCheckedChange">
                  <draggable
                    :list="dynamicColumns"
                    item-key="prop"
                    handle=".column-drag-handle"
                    :animation="220"
                    ghost-class="column-drag-ghost"
                    class="checkbox-grid"
                    @end="handleColumnDragEnd"
                  >
                    <template #item="{ element }">
                      <div class="grid-item">
                        <div class="column-drag-card">
                          <span class="column-drag-handle" title="拖动调整顺序">
                            <i class="el-icon-rank"></i>
                          </span>
                          <el-checkbox :label="element.prop" border size="medium" class="fixed-card-checkbox">
                            <span class="checkbox-label-text" :title="element.label">{{ element.label }}</span>
                          </el-checkbox>
                        </div>
                      </div>
                    </template>
                  </draggable>
                </el-checkbox-group>

                <div v-if="dynamicColumns.length === 0" class="empty-params">
                  <div v-if="loading" class="loading-state">
                    <i class="el-icon-loading"></i> 正在分析设备参数...
                  </div>
                  <div v-else class="no-data-state">
                    <i class="el-icon-warning-outline"></i>
                    <span>暂无可用参数，请先选择有效的监测设备</span>
                  </div>
                </div>
              </div>
            </div>
          </el-popover>

          <div style="display: flex; align-items: center; margin-left: 10px; gap: 15px; border-left: 1px solid #dcdfe6; padding-left: 15px; height: 36px;">
            <el-checkbox v-model="showChartOpt">显示曲线</el-checkbox>
            <el-checkbox v-model="showTableOpt">显示数据</el-checkbox>
          </div>
        </div>

      </div>
    </div>

    <div v-if="showData && chartLoading && isSharding" class="standalone-progress">
      <div class="progress-header">
        <span><i class="el-icon-loading" style="color: #409EFF; margin-right: 5px;"></i> {{ chartLoadingText }}</span>
        <span class="progress-hint">正在扫描全量历史数据，这可能需要一点时间...</span>
      </div>
      <el-progress :percentage="loadProgress" :stroke-width="10" color="#409EFF"></el-progress>
    </div>

    <div v-if="!canShowContent" class="empty-state-container">
      <el-empty :description="emptyStateDescription" :image-size="200">
        <template #description>
          <div class="empty-tip-text">
            <h3>{{ emptyStateTitle }}</h3>
            <div v-if="!showData">
              <p>1. 请在上方依次选择所属部门、监测站点和网关设备</p>
              <p>2. 确认“采集时间”（默认近1天）</p>
            </div>
            <div v-else>
              <div v-if="chartLoading">
                <p style="color: #E6A23C; font-weight: bold; font-size: 16px;">
                  <i class="el-icon-loading"></i> 数据后台解析中...
                </p>
                <p style="color: #909399; font-size: 13px; margin-top: 10px;">请稍候，上方“显示参数”按钮将在解析完成后解锁</p>
              </div>
              <div v-else>
                <p style="color: #409EFF; font-weight: bold; font-size: 16px;">
                  <i class="el-icon-success"></i> 设备数据解析完毕
                </p>
                <p style="margin-top: 10px;">请点击上方右侧的 <el-tag size="medium" effect="dark"><i
                      class="el-icon-s-operation"></i> 显示参数</el-tag> 按钮</p>
                <p style="color: #909399; font-size: 13px;">勾选您需要查看的数据类型以生成监测曲线图</p>
              </div>
            </div>
          </div>
        </template>
      </el-empty>
    </div>

    <div class="chart-wrapper" v-if="canShowContent && showChartOpt">
      <div v-show="chartLoading" class="chart-loading-mask">
        <i class="el-icon-loading" style="font-size: 24px; margin-bottom: 10px;"></i>
        <span style="font-weight: bold;">{{ chartLoadingText }}</span>
        <el-progress :percentage="loadProgress" v-if="isSharding" style="width: 300px; margin-top: 15px;"></el-progress>
      </div>
      <div ref="chartRef" style="width: 100%; height: 600px;"></div>
    </div>

    <div v-if="canShowContent && showTableOpt" class="pivot-table-wrapper">
      <div ref="pivotTopScrollbar" class="pivot-top-scrollbar" @scroll="handleTopScrollbarScroll">
        <div ref="pivotTopScrollbarInner" class="pivot-top-scrollbar-inner"></div>
      </div>

      <el-table ref="pivotTable" v-loading="loading" :data="pivotedDataList" border stripe
        class="pivot-table" height="800" style="width: 100%; margin-bottom: 10px;" empty-text="此时间段内暂无数据">
      
        <el-table-column label="日期" align="center" prop="fullTime" width="160" fixed="left" />

        <el-table-column v-for="col in filteredDynamicColumns" :key="col.prop" :label="col.label" align="center" min-width="140">
          <template v-slot="scope">
            <span v-if="scope.row[col.prop] !== undefined && scope.row[col.prop] !== null"
              :class="scope.row[`${col.prop}_alarm`] ? 'alarm-value' : 'normal-value'"
              :title="scope.row[`${col.prop}_alarmMessage`] || ''">
              {{ formatVal(scope.row[col.prop], col.prop.replace('type_', '')) }}
            </span>
            <span v-else style="color: #C0C4CC;">-</span>
          </template>
        </el-table-column>
        
      </el-table>
    </div>

    <div v-if="canShowContent && showTableOpt && total > 0"
      style="text-align: right; margin-top: 5px; margin-bottom: 10px; color: #909399; font-size: 12px; padding-right: 10px;">
      <i class="el-icon-s-data"></i> 本页聚合数据：<span style="color: #409EFF; font-weight: bold;">{{ pivotedDataList.length }}</span> 条
    </div>

    <pagination v-show="canShowContent && showTableOpt && total > 0" :total="total" v-model:page="queryParams.pageNum"
      v-model:limit="queryParams.pageSize" :pageSizes="[800, 2000, 5000]"
      layout="prev, pager, next, jumper"
      @pagination="getList" />

    <el-dialog title="导出数据 (Excel)" v-model="exportOpen" width="700px" append-to-body :close-on-click-modal="false">
      <el-form label-width="100px" :model="exportForm" v-loading="exportDataLoading"
        :element-loading-text="exportLoadingText" element-loading-spinner="el-icon-loading">
        <el-form-item label="选择时间">
          <div class="date-range-panel export-date-range-panel">
            <el-date-picker v-model="exportDateRange" type="datetimerange" range-separator="至" start-placeholder="开始"
              end-placeholder="结束" value-format="YYYY-MM-DD HH:mm:ss" :shortcuts="exportPickerShortcuts"
              :default-time="defaultTime" style="width: 100%" @change="autoCheckParams"></el-date-picker>
            <div class="date-range-actions export-date-actions">
              <el-button plain size="small" @click="applyCurrentEndTime('export')">截至当前</el-button>
              <span class="quick-range-label">自定义天数</span>
              <el-input-number v-model="exportCustomRangeDays" :min="1" :max="365" :step="1" size="small"
                controls-position="right" class="quick-days-input"></el-input-number>
              <span class="quick-range-unit">天</span>
              <el-button type="primary" plain size="small" @click="applyCustomDaysRange('export')">查询至今</el-button>
            </div>
          </div>
        </el-form-item>
        <div style="background: #f8f9fa; padding: 15px; border-radius: 4px; margin-bottom: 20px;">
          <h4 style="margin: 0 0 15px 0; color: #606266;">1. 筛选范围</h4>
          <el-row :gutter="20">
            <el-col :span="12">
              <el-form-item label="监测站点" label-width="80px">
                <el-select v-model="exportForm.stationName" placeholder="全部站点" clearable filterable style="width: 100%"
                  @change="handleExportStationChange">
                  <el-option v-for="item in exportStationOptions" :key="item.stationId" :label="item.stationName"
                    :value="item.stationName" />
                </el-select>
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="网关设备" label-width="80px">
                <el-select v-model="exportForm.gatewayId" placeholder="全部网关" clearable filterable style="width: 100%"
                  :disabled="!exportForm.stationName && exportGatewayOptions.length === 0"
                  @change="handleExportGatewayChange">
                  <el-option v-for="item in exportGatewayOptions" :key="item.gatewayId" :label="item.gatewayName"
                    :value="item.gatewayId" />
                </el-select>
              </el-form-item>
            </el-col>
          </el-row>
          <el-form-item label="传感器" label-width="80px">
            <el-select v-model="exportForm.sensorIds" placeholder="全部传感器 (可多选)" multiple collapse-tags clearable
              filterable style="width: 100%" @change="handleExportSensorChange">
              <el-option v-for="s in exportSensorOptions" :key="s.sensorId" :label="s.sensorName" :value="s.sensorId" />
            </el-select>
          </el-form-item>
        </div>
        <div style="background: #f8f9fa; padding: 15px; border-radius: 4px; margin-bottom: 20px;">
          <h4 style="margin: 0 0 15px 0; color: #606266;">2. 选择参数 <span
              style="font-size: 12px; font-weight: normal; color: #E6A23C; margin-left: 10px;">(根据条件动态加载)</span></h4>
          <el-checkbox :indeterminate="isExportIndeterminate" v-model="isExportCheckAll"
            @change="handleExportCheckAllChange" :disabled="exportAvailableTypes.length === 0">全选</el-checkbox>
          <div style="margin: 10px 0;"></div>

          <el-checkbox-group v-model="exportForm.selectedTypes" @change="handleExportCheckedChange">
            <el-row v-if="exportAvailableTypes.length > 0">
              <el-col :span="8" v-for="typeItem in exportAvailableTypes" :key="typeItem.dictValue">
                <el-checkbox :label="typeItem.dictValue">{{ typeItem.dictLabel }}</el-checkbox>
              </el-col>
            </el-row>
            <div v-else style="color: #909399; font-size: 13px; padding: 10px 0;">
              <i class="el-icon-warning-outline"></i> 请选择筛选条件以加载参数
            </div>
          </el-checkbox-group>

        </div>
      </el-form>
      <div slot="footer" class="dialog-footer">
        <el-button type="primary" @click="confirmExport" :loading="exportLoading"
          :disabled="exportDataLoading || exportForm.selectedTypes.length === 0">确 定 导 出</el-button>
        <el-button @click="exportOpen = false">取 消</el-button>
      </div>
    </el-dialog>

    <el-dialog title="选择所属部门" v-model="deptDialogOpen" width="400px" append-to-body>
      <div
        style="border: 1px solid #ebeef5; border-radius: 4px; padding: 10px; min-height: 300px; max-height: 500px; overflow-y: auto; background-color: #fafbfc;">
        <el-tree :data="deptTreeOptions" :props="deptTreeProps" :expand-on-click-node="false" default-expand-all
          highlight-current @node-click="handleDeptNodeClick">
          <template #default="{ node, data }">
            <span style="font-size: 14px;">
              <i class="el-icon-folder" style="margin-right: 5px; color: #409EFF;"
                v-if="data.children && data.children.length > 0"></i>
              <i class="el-icon-document" style="margin-right: 5px; color: #909399;" v-else></i>
              <span>{{ node.label }}</span>
            </span>
          </template>
        </el-tree>
      </div>
    </el-dialog>

    <el-dialog :title="title" v-model="open" width="600px" append-to-body>
      <el-form ref="form" :model="form" :rules="rules" label-width="140px">
        <el-form-item label="传感器ID" prop="sensorId"><el-input v-model="form.sensorId" /></el-form-item>
        <el-form-item label="网关ID" prop="gatewayId"><el-input v-model="form.gatewayId" /></el-form-item>
        <el-form-item label="日期" prop="dataDate"><el-date-picker v-model="form.dataDate" type="date" /></el-form-item>
        <el-form-item label="时间" prop="dataTime"><el-time-picker v-model="form.dataTime" value-format="HH:mm:ss"
            format="HH:mm:ss" /></el-form-item>
        <el-form-item label="数值" prop="value"><el-input v-model="form.value" /></el-form-item>
        <el-form-item label="备注" prop="remark"><el-input v-model="form.remark" type="textarea" /></el-form-item>
      </el-form>
      <div slot="footer" class="dialog-footer">
        <el-button type="primary" @click="submitForm">确 定</el-button>
        <el-button @click="cancel">取 消</el-button>
      </div>
    </el-dialog>

    <el-dialog title="采集数据详情" v-model="openView" width="700px" append-to-body>
      <el-descriptions border :column="2" label-width="120px">
        <el-descriptions-item label="传感器名称">{{ form.sensorName }}</el-descriptions-item>
        <el-descriptions-item label="所属网关名称">{{ form.gatewayName }} </el-descriptions-item>
        <el-descriptions-item label="采集日期">{{ parseTime(form.dataDate, '{y}-{m}-{d}') }}</el-descriptions-item>
        <el-descriptions-item label="采集时间">{{ form.dataTime }}</el-descriptions-item>
        <el-descriptions-item label="采集数值"><span style="color: #409EFF; font-weight: bold;">{{ form.value
        }}</span></el-descriptions-item>
        <el-descriptions-item label="数据单位">{{ DictLabel(al_data_unit, form.dataUnit) || form.dataUnit
        }}</el-descriptions-item>
        <el-descriptions-item label="数据类型">{{ DictLabel(al_data_type, form.dataType) || form.dataType
        }}</el-descriptions-item>
        <el-descriptions-item label="备注" :span="2">{{ form.remark }}</el-descriptions-item>
      </el-descriptions>
      <div slot="footer" class="dialog-footer" style="text-align: center; margin-top: 20px;">
        <el-button type="primary" @click="openView = false">关 闭</el-button>
      </div>
    </el-dialog>

    <el-dialog title="独立坐标系(分区)配置" v-model="yAxisConfigOpen" width="700px" append-to-body>
      <div style="margin-bottom: 20px;">
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px;">
          <span style="font-weight: bold; font-size: 15px;">1. 独立坐标系(分区)管理</span>
          <el-button type="success" plain size="mini" icon="el-icon-plus" @click="addYAxis">新增独立坐标系</el-button>
        </div>
        <el-table :data="yAxesList" border size="small">
          <el-table-column label="图表分区名称" min-width="200">
            <template v-slot="scope">
              <el-input v-model="scope.row.name" size="small" placeholder="如: 水位专用图表"></el-input>
            </template>
          </el-table-column>
          <el-table-column label="操作" width="100" align="center">
            <template v-slot="scope">
              <el-button type="text" style="color: #F56C6C;" @click="removeYAxis(scope.$index)"
                :disabled="yAxesList.length <= 1">删除</el-button>
            </template>
          </el-table-column>
        </el-table>
      </div>

      <div>
        <div style="margin-bottom: 10px;">
          <span style="font-weight: bold; font-size: 15px;">2. 参数映射配置</span>
          <span style="font-size: 12px; color: #909399; margin-left: 10px;">将勾选的参数划分到特定的分区中单独显示</span>
        </div>
        <el-table :data="filteredDynamicColumns" border size="small" height="250">
          <el-table-column label="已选参数名称" prop="label" min-width="150"></el-table-column>
          <el-table-column label="分配至指定坐标系" min-width="200">
            <template v-slot="scope">
              <el-select v-model="paramAxisMapping[scope.row.prop]" size="small" style="width: 100%;">
                <el-option v-for="axis in yAxesList" :key="axis.id" :label="axis.name" :value="axis.id"></el-option>
              </el-select>
            </template>
          </el-table-column>
        </el-table>
      </div>

      <div slot="footer" class="dialog-footer">
        <el-button type="primary" @click="saveYAxisConfig">保存并刷新图表</el-button>
        <el-button @click="yAxisConfigOpen = false">取 消</el-button>
      </div>
    </el-dialog>
  </div>


</template>

<script>
import { listData, listAllData, getData, delData, addData, updateData } from "@/api/aulibrain/data"
import { listGateway, listAllGateway } from "@/api/aulibrain/gateway"
import { listStation, listAllStation } from "@/api/aulibrain/station"
import { listSensor } from "@/api/aulibrain/sensor";
import { getDicts } from '@/api/system/dict/data'
import { selectDictLabel } from '@/utils/dictHelper'
import FileSaver from "file-saver";
import * as echarts from 'echarts';
import { formatSensorValue } from "@/utils/sensor";
import { listDept } from "@/api/system/dept";
import draggable from "vuedraggable/dist/vuedraggable.common"

export default {
  name: "Data",
  components: {
    draggable
  },
  data() {
    return {
      showData: false,

      loading: false,
      chartLoading: false,
      chartLoadingText: '',
      loadProgress: 0,
      isSharding: false,
      deviceOptionsLoading: true,

      ids: [],
      single: true,
      multiple: true,
      showSearch: true,
      total: 0,
      dataList: [],
      title: "",
      open: false,
      openView: false,
      startDate: '',
      endDate: '',
      customRangeDays: 1,
      exportCustomRangeDays: 1,
      selectedDept: null,
      selectedDeptName: '',
      deptDialogOpen: false,
      deptOptions: [],
      deptTreeOptions: [],
      deptTreeProps: {
        children: 'children',
        label: 'deptName'
      },
      availableStations: [],
      availableGateways: [],
      selectedStation: null,
      selectedGateway: null,

      stationOptions: [],
      gatewayOptions: [],

      queryParams: {
        pageNum: 1,
        pageSize: 2000,
        sensorId: null,
        sensorName: null,
        gatewayName: null,
        stationName: null,
        dataDate: null,
        dataTime: null,
        value: null,
        alarmThreshold: null,
        alarmSmsSent: null,
        dataType: null,
        dataUnit: null,
      },
      form: {},
      rules: {},
      al_data_type: [],
      al_data_unit: [],
      showChartOpt: true,
      showTableOpt: true,
      pivotedDataList: [],
      dynamicColumns: [],

      visibleColumnProps: [],

      isColumnCheckAll: false,
      isColumnIndeterminate: false,

      exportOpen: false,
      exportDateRange: [],
      exportLoading: false,
      exportDataLoading: false,
      exportLoadingText: "正在分析...",
      defaultTime: [new Date(2000, 1, 1, 0, 0, 0), new Date(2000, 1, 1, 23, 59, 59)],

      exportForm: {
        stationName: null,
        gatewayId: null,
        sensorIds: [],
        selectedTypes: []
      },
      exportStationOptions: [],
      exportGatewayOptions: [],
      exportSensorOptions: [],
      exportAvailableTypes: [],

      isExportCheckAll: true,
      isExportIndeterminate: false,

      chartDataCache: [],
      resizeObserver: null,
      yAxisConfigOpen: false,
      yAxesList: [
        { id: 'default', name: '主坐标系' }
      ],
      paramAxisMapping: {},
      showPivotTopScrollbar: false,
      pivotScrollbarSyncing: false,
      pivotBodyScrollEl: null,
    }
  },
  computed: {
    mainPickerShortcuts() {
      return this.buildPickerShortcuts();
    },

    exportPickerShortcuts() {
      return this.buildPickerShortcuts();
    },

    filteredDynamicColumns() {
      if (!this.visibleColumnProps || this.visibleColumnProps.length === 0) {
        return [];
      }
      return this.dynamicColumns.filter(col => this.visibleColumnProps.includes(col.prop));
    },

    canShowContent() {
      return this.showData && this.visibleColumnProps.length > 0;
    },

    emptyStateTitle() {
      if (!this.showData) {
        return "请选择查询条件";
      } else {
        return "请选择展示参数";
      }
    },
    emptyStateDescription() {
      return "请先选择监测设备、采集时间（默认展示近1天）和展示参数";
    }
  },

  watch: {
    visibleColumnProps: {
      handler(val) {
        if (val.length === 0) {
          if (this.chartInstance) {
            this.chartInstance.dispose();
            this.chartInstance = null;
          }
          return;
        }

        this.$nextTick(() => {
          if (this.chartDataCache && this.chartDataCache.length > 0) {
            const pivotRows = this.convertRawToPivot(this.chartDataCache);
            this.updateChart(pivotRows);
          } else {
            if (this.chartInstance) this.updateChart([]);
          }
          if (this.chartInstance) this.chartInstance.resize();
        });
      },
      deep: true
    },
    showChartOpt(newVal) {
      if (newVal) {
        this.$nextTick(() => {
          if (this.chartDataCache && this.chartDataCache.length > 0) {
            const pivotRows = this.convertRawToPivot(this.chartDataCache);
            this.updateChart(pivotRows, false);
          }
        });
      }
    }
  },
  created() {
    const range = this.getFormattedRangeByDays(1);
    this.startDate = range[0];
    this.endDate = range[1];

    Promise.all([
      getDicts('al_sensor_datatype'),
      getDicts('al_sensor_unit'),
      this.initHierarchyData()
    ]).then(([typeResp, unitResp]) => {
      this.al_data_type = typeResp.data || []
      this.al_data_unit = unitResp.data || []
    }).finally(() => {

    })
  },
  mounted() {
    this.initChart();
    if (this.$refs.chartRef) {
      this.resizeObserver = new ResizeObserver(() => {
        this.resizeChart();
      });
      this.resizeObserver.observe(this.$refs.chartRef);
    }
    this.syncPivotTopScrollbar();
  },
  updated() {
    this.syncPivotTopScrollbar();
  },
  beforeUnmount() {
    if (this.resizeObserver) {
      this.resizeObserver.disconnect();
    }
    if (this.pivotBodyScrollEl) {
      this.pivotBodyScrollEl.removeEventListener('scroll', this.handlePivotBodyScroll);
      this.pivotBodyScrollEl = null;
    }
    if (this.chartInstance) {
      this.chartInstance.dispose();
    }
  },
  methods: {
    getPivotTableBodyWrapper() {
      const table = this.$refs.pivotTable;
      if (!table || !table.$el) {
        return null;
      }
      return table.$el.querySelector('.el-table__body-wrapper');
    },
    bindPivotBodyScroll() {
      const bodyWrapper = this.getPivotTableBodyWrapper();
      if (this.pivotBodyScrollEl === bodyWrapper) {
        return bodyWrapper;
      }
      if (this.pivotBodyScrollEl) {
        this.pivotBodyScrollEl.removeEventListener('scroll', this.handlePivotBodyScroll);
      }
      this.pivotBodyScrollEl = bodyWrapper;
      if (this.pivotBodyScrollEl) {
        this.pivotBodyScrollEl.addEventListener('scroll', this.handlePivotBodyScroll, { passive: true });
      }
      return bodyWrapper;
    },
    getPivotTableScrollWidth() {
      const table = this.$refs.pivotTable;
      if (!table || !table.$el) {
        return 0;
      }

      const headerTable = table.$el.querySelector('.el-table__header-wrapper .el-table__header');
      const bodyTable = table.$el.querySelector('.el-table__body-wrapper .el-table__body');

      return Math.max(
        headerTable ? Math.ceil(headerTable.getBoundingClientRect().width) : 0,
        headerTable ? headerTable.scrollWidth || 0 : 0,
        bodyTable ? Math.ceil(bodyTable.getBoundingClientRect().width) : 0,
        bodyTable ? bodyTable.scrollWidth || 0 : 0
      );
    },
    syncPivotTopScrollbar() {
      this.$nextTick(() => {
        requestAnimationFrame(() => {
          const topScrollbar = this.$refs.pivotTopScrollbar;
          const topScrollbarInner = this.$refs.pivotTopScrollbarInner;
          const bodyWrapper = this.bindPivotBodyScroll();

          if (!topScrollbar || !topScrollbarInner || !bodyWrapper) {
            return;
          }

          const scrollWidth = this.getPivotTableScrollWidth();
          const clientWidth = bodyWrapper.clientWidth || 0;
          const contentWidth = Math.max(scrollWidth, clientWidth);

          topScrollbarInner.style.width = `${contentWidth}px`;
          this.showPivotTopScrollbar = scrollWidth > clientWidth + 1;
          topScrollbar.scrollLeft = bodyWrapper.scrollLeft;
        });
      });
    },
    handleTopScrollbarScroll() {
      const topScrollbar = this.$refs.pivotTopScrollbar;
      const table = this.$refs.pivotTable;
      const bodyWrapper = this.getPivotTableBodyWrapper();
      if (!topScrollbar || !bodyWrapper || this.pivotScrollbarSyncing) {
        return;
      }

      this.pivotScrollbarSyncing = true;
      if (table && typeof table.setScrollLeft === 'function') {
        table.setScrollLeft(topScrollbar.scrollLeft);
      } else {
        bodyWrapper.scrollLeft = topScrollbar.scrollLeft;
        const headerWrapper = table && table.$el ? table.$el.querySelector('.el-table__header-wrapper') : null;
        if (headerWrapper) {
          headerWrapper.scrollLeft = topScrollbar.scrollLeft;
        }
      }
      this.pivotScrollbarSyncing = false;
    },
    handlePivotBodyScroll() {
      const topScrollbar = this.$refs.pivotTopScrollbar;
      const bodyWrapper = this.getPivotTableBodyWrapper();
      if (!topScrollbar || !bodyWrapper || this.pivotScrollbarSyncing) {
        return;
      }

      this.pivotScrollbarSyncing = true;
      topScrollbar.scrollLeft = bodyWrapper.scrollLeft;
      this.pivotScrollbarSyncing = false;
    },
    buildPickerShortcuts() {
      return [
        {
          text: '今日至今',
          value: () => this.getTodayRange()
        },
        {
          text: '近24小时至今',
          value: () => this.getDateRangeByDays(1)
        },
        {
          text: '近3天至今',
          value: () => this.getDateRangeByDays(3)
        },
        {
          text: '近7天至今',
          value: () => this.getDateRangeByDays(7)
        },
        {
          text: '近30天至今',
          value: () => this.getDateRangeByDays(30)
        }
      ];
    },
    handleDeptChange(deptId) {
      this.selectedStation = null;
      this.selectedGateway = null;
      this.availableGateways = [];

      if (deptId) {
if (this.stationOptions.length > 0) {
}
        this.availableStations = this.stationOptions.filter(s => s.deptId == deptId);

if (this.availableStations.length === 0 && this.stationOptions.length > 0) {
          this.$modal.msgWarning("当前选中部门下无站点，或关联字段不匹配，请按 F12 查看控制台");
        }
      } else {
        this.availableStations = [];
      }
      this.handleQuery();
    },
    handleStationChange(stationId) {
      this.selectedGateway = null;
      if (stationId) {
        this.availableGateways = this.gatewayOptions.filter(g => g.stationId === stationId);
      } else {
        this.availableGateways = [];
      }
      this.handleQuery();
    },
    handleDeptNodeClick(data) {
      this.selectedDept = data.deptId;
      this.selectedDeptName = data.deptName;
      this.deptDialogOpen = false;
      this.handleDeptChange(data.deptId);
    },
    clearDeptSelection() {
      this.selectedDept = null;
      this.selectedDeptName = '';
      this.deptDialogOpen = false;

      this.handleDeptChange(null);
    },

    getDateRangeByDays(days) {
      const validDays = Math.max(1, Number(days) || 1);
      const end = new Date();
      const start = new Date(end.getTime() - validDays * 24 * 60 * 60 * 1000);
      return [start, end];
    },

    getTodayRange() {
      const end = new Date();
      const start = new Date();
      start.setHours(0, 0, 0, 0);
      return [start, end];
    },

    getFormattedRangeByDays(days) {
      const [start, end] = this.getDateRangeByDays(days);
      return [this.parseTime(start), this.parseTime(end)];
    },

    setRangeValue(target, range, triggerQuery = true) {
      if (target === 'export') {
        this.exportDateRange = range;
        if (triggerQuery) {
          this.autoCheckParams();
        }
        return;
      }

      this.dateRange = range;
      if (triggerQuery) {
        this.handleQuery();
      }
    },

    applyCurrentEndTime(target = 'main') {
      const now = this.parseTime(new Date());
      const currentRange = target === 'export' ? this.exportDateRange : this.dateRange;
      const fallbackDays = target === 'export' ? this.exportCustomRangeDays : this.customRangeDays;

      if (currentRange && currentRange.length === 2 && currentRange[0]) {
        this.setRangeValue(target, [currentRange[0], now]);
        return;
      }

      this.setRangeValue(target, this.getFormattedRangeByDays(fallbackDays));
    },

    applyCustomDaysRange(target = 'main') {
      const customDays = target === 'export' ? this.exportCustomRangeDays : this.customRangeDays;
      const validDays = Math.max(1, Number(customDays) || 1);

      if (target === 'export') {
        this.exportCustomRangeDays = validDays;
      } else {
        this.customRangeDays = validDays;
      }

      this.setRangeValue(target, this.getFormattedRangeByDays(validDays));
    },

    handleColumnCheckAllChange(val) {
      this.visibleColumnProps = val ? this.dynamicColumns.map(col => col.prop) : [];
      this.isColumnIndeterminate = false;
    },
    handleColumnDragEnd() {
      this.dynamicColumns = [...this.dynamicColumns];
      this.syncPivotTopScrollbar();
    },
    handleColumnCheckedChange(value) {
      const checkedCount = value.length;
      this.isColumnCheckAll = checkedCount === this.dynamicColumns.length;
      this.isColumnIndeterminate = checkedCount > 0 && checkedCount < this.dynamicColumns.length;
    },

    handleExportCheckAllChange(val) {
      this.exportForm.selectedTypes = val ? this.exportAvailableTypes.map(item => item.dictValue) : [];
      this.isExportIndeterminate = false;
    },
    handleExportCheckedChange(value) {
      this.updateExportCheckState();
    },
    updateExportCheckState() {
      const checkedCount = this.exportForm.selectedTypes.length;
      const totalCount = this.exportAvailableTypes.length;
      this.isExportCheckAll = totalCount > 0 && checkedCount === totalCount;
      this.isExportIndeterminate = checkedCount > 0 && checkedCount < totalCount;
    },

    formatVal(val, type) {
      return formatSensorValue(val, type);
    },
    handleChartLogic() {
      this.chartLoading = true;
      this.chartLoadingText = "正在分析数据...";

      const params = { ...this.queryParams, pageNum: 1, pageSize: 1 };
      listData(params).then(res => {
        const total = res.total || 0;
        if (total > 10000) {
          this.fetchShardedChartData(total);
        } else {
          this.fetchDefaultChartData();
        }
      }).catch(() => {
        this.fetchDefaultChartData();
      });
    },

    fetchDefaultChartData() {
      this.chartLoading = true;
      this.isSharding = false;
      this.chartLoadingText = "正在加载图表数据...";

      const params = { ...this.queryParams, pageNum: 1, pageSize: 10000 };

      listData(params).then(res => {
        let rows = this.filterBySelectedGateways(res.rows || []);
        this.chartDataCache = Object.freeze(rows);
        this.updateDynamicColumns(this.chartDataCache);
        if (this.visibleColumnProps.length > 0) {
          const pivotRows = this.convertRawToPivot(this.chartDataCache);
          this.updateChart(pivotRows, false);
        }
      }).finally(() => {
        this.chartLoading = false;
      });
    },

    async fetchShardedChartData(total) {
      this.chartLoading = true;
      this.isSharding = true;
      this.chartLoadingText = "正在分片加载海量数据...";
      this.loadProgress = 0;
      this.chartDataCache = [];

      const pageSize = 10000;
      const pages = Math.ceil(total / pageSize);
      let loaded = 0;
      const maxPages = Math.min(pages, 50);

      for (let i = 1; i <= maxPages; i++) {
        const params = { ...this.queryParams, pageNum: i, pageSize: pageSize };
        try {
          const res = await listData(params);
          let rows = this.filterBySelectedGateways(res.rows || []);
          const newCache = this.chartDataCache.concat(rows);
          this.chartDataCache = Object.freeze(newCache);
          this.updateDynamicColumns(this.chartDataCache);

          loaded++;
          this.loadProgress = Math.floor((loaded / maxPages) * 100);
          if (this.visibleColumnProps.length > 0) {
            const pivotRows = this.convertRawToPivot(this.chartDataCache);
            this.updateChart(pivotRows, loaded > 1);
          }
        } catch (e) {
          console.error("某分片加载失败", e);
        }
      }
      this.chartLoading = false;
      this.isSharding = false;
    },
    updateDynamicColumns(rawRows) {
      if (!rawRows || rawRows.length === 0) return;
      const typeMap = new Map();
      const metaMap = new Map();

      const getTypeSort = (dataType) => {
        const dict = this.al_data_type.find(d => d.dictValue == dataType);
        return dict ? parseInt(dict.dictSort || 0) : 9999;
      };
      this.dynamicColumns.forEach(col => {
        typeMap.set(col.prop, col.label);
        metaMap.set(col.prop, {
          sensorId: col.sensorId ?? null,
          sensorName: col.sensorName || '',
          sensorOrder: col.sensorOrder ?? 9999,
          typeSort: col.typeSort ?? getTypeSort(col.prop.replace('type_', ''))
        });
      });

      let sensorOrderSeed = metaMap.size;

      rawRows.forEach(item => {
        const propKey = `type_${item.dataType}`;
        const existedMeta = metaMap.get(propKey);
        const nextMeta = {
          sensorId: item.sensorId ?? existedMeta?.sensorId ?? null,
          sensorName: item.sensorName || existedMeta?.sensorName || '',
          sensorOrder: existedMeta?.sensorOrder,
          typeSort: getTypeSort(item.dataType)
        };

        if (nextMeta.sensorOrder === undefined) {
          nextMeta.sensorOrder = sensorOrderSeed++;
        }

        metaMap.set(propKey, nextMeta);

        if (!typeMap.has(propKey)) {
          const typeLabel = this.DictLabel(this.al_data_type, item.dataType) || item.dataType;
          const unitLabel = this.DictLabel(this.al_data_unit, item.dataUnit) || '';
          const headerLabel = unitLabel ? `${typeLabel}(${unitLabel})` : String(typeLabel);
          typeMap.set(propKey, headerLabel);
        }
      });

      const cols = [];
      typeMap.forEach((label, prop) => {
        const meta = metaMap.get(prop) || {};
        cols.push({
          prop: prop,
          label: label,
          sensorId: meta.sensorId ?? null,
          sensorName: meta.sensorName || '',
          sensorOrder: meta.sensorOrder ?? 9999,
          typeSort: meta.typeSort ?? getTypeSort(prop.replace('type_', ''))
        });
      });
      cols.sort((a, b) => {
        if (a.sensorOrder !== b.sensorOrder) return a.sensorOrder - b.sensorOrder;
        if (a.typeSort !== b.typeSort) return a.typeSort - b.typeSort;
        return String(a.label).localeCompare(String(b.label), 'zh-CN');
      });

      this.dynamicColumns = cols;
    },
    convertRawToPivot(rawRows) {
      if (!rawRows || rawRows.length === 0) return [];
      const groupedData = new Map();

      rawRows.forEach(item => {
        let shortTime = item.dataTime;
        if (shortTime && shortTime.length >= 5) {
          shortTime = shortTime.substring(0, 5);
        }
        const dateStr = this.parseTime(item.dataDate, '{y}-{m}-{d}');
        const timeKey = `${dateStr} ${shortTime}_${item.gatewayId}`;

        if (!groupedData.has(timeKey)) {
          groupedData.set(timeKey, {
            fullTime: `${dateStr} ${shortTime}`,
            gatewayName: item.gatewayName
          });
        }
        const rowObj = groupedData.get(timeKey);
        const propKey = `type_${item.dataType}`;
        rowObj[propKey] = item.value;
        rowObj[`${propKey}_alarm`] = Boolean(item.alarmStatus);
        rowObj[`${propKey}_alarmMessage`] = item.alarmMessage || '';
      });
      return Array.from(groupedData.values());
    },

    initHierarchyData() {
      this.deviceOptionsLoading = true;
      return new Promise((resolve) => {
        Promise.all([
          listDept(),
          listAllStation(),
          listAllGateway()
        ]).then(([deptRes, stationRes, gatewayRes]) => {
          this.deptOptions = deptRes.data || deptRes.rows || [];
          this.deptTreeOptions = this.buildDeptTree(this.deptOptions);

          this.stationOptions = stationRes.data || stationRes.rows || [];
          this.gatewayOptions = gatewayRes.data || gatewayRes.rows || [];
          resolve();
        }).catch(err => {
          console.error("设备数据加载失败", err);
          this.$modal.msgError("设备列表加载失败，请刷新页面重试");
        }).finally(() => {
          this.deviceOptionsLoading = false;
        });
      });
    },
    buildDeptTree(data) {
      const treeData = JSON.parse(JSON.stringify(data));
      const childrenListMap = {};
      const nodeIds = {};
      const tree = [];

      for (let d of treeData) {
        let parentId = d.parentId;
        if (childrenListMap[parentId] == null) {
          childrenListMap[parentId] = [];
        }
        nodeIds[d.deptId] = d;
        childrenListMap[parentId].push(d);
      }

      for (let d of treeData) {
        let parentId = d.parentId;
        if (nodeIds[parentId] == null) {
          tree.push(d);
        }
      }

      for (let t of tree) {
        adaptToChildrenList(t);
      }

      function adaptToChildrenList(o) {
        if (childrenListMap[o.deptId] !== null && childrenListMap[o.deptId] !== undefined) {
          o.children = childrenListMap[o.deptId];
        }
        if (o.children) {
          for (let c of o.children) {
            adaptToChildrenList(c);
          }
        }
      }
      return tree;
    },


    handleQuery() {
      if (this.selectedGateway) {
        this.showData = true;
        this.queryParams.pageNum = 1;
        this.dynamicColumns = [];
        this.visibleColumnProps = [];
        this.getList();
        this.handleChartLogic();
      } else {
        this.showData = false;
        this.dataList = [];
        this.pivotedDataList = [];
        this.visibleColumnProps = [];
        this.isColumnCheckAll = false;
        if (this.chartInstance) {
          this.chartInstance.dispose();
          this.chartInstance = null;
        }
      }
    },


    getList() {
      this.loading = true;

      this.queryParams.params = {};
      this.queryParams.gatewayName = this.selectedGateway;
      if (this.startDate && this.endDate) {
        this.queryParams.params["beginTime"] = this.startDate;
        this.queryParams.params["endTime"] = this.endDate;
      }
      listData(this.queryParams).then(response => {
        let filteredRows = this.filterBySelectedGateways(response.rows || []);

        this.dataList = filteredRows;
        this.total = response.total;
        this.processPivotData(filteredRows);

        this.loading = false;
      }).catch(() => {
        this.loading = false;
      });
    },

    filterBySelectedGateways(rows) {
      if (!this.selectedGateway) {
        return rows;
      }
      return rows.filter(item => item.gatewayName === this.selectedGateway);
    },

    initChart() {
      if (this.$refs.chartRef) {
        this.chartInstance = echarts.init(this.$refs.chartRef);
        this.chartInstance.setOption({
          title: { text: '监测数据趋势图', left: 'left', top: 5 },
          tooltip: { trigger: 'axis' },
          grid: { left: '3%', right: '4%', bottom: '15%', top: 80, containLabel: true },
          xAxis: { type: 'category', boundaryGap: false, data: [] },
          yAxis: { type: 'value' },
          series: []
        });
      }
    },

    resizeChart() {
      if (this.chartInstance) {
        this.chartInstance.resize();
      }
    },

    updateChart(rows, keepState = false) {
      if (this.$refs.chartRef && this.chartInstance) {
        const oldDom = this.chartInstance.getDom();
        if (oldDom !== this.$refs.chartRef) {
          this.chartInstance.dispose();
          this.chartInstance = null;
        }
      }

      if (!this.chartInstance) {
        this.initChart();
        if (!this.chartInstance) return;
      }
      const gridCount = this.yAxesList.length;
      const requiredHeight = Math.max(450, gridCount * 250 + 150);
      if (this.$refs.chartRef) {
        this.$refs.chartRef.style.height = requiredHeight + 'px';
        this.chartInstance.resize();
      }
      const grids = [];
      const xAxes = [];
      const yAxes = [];
      const dataZoomXIndices = [];
      const topOffset = 35;
      const bottomOffset = 80;
      const availableHeight = requiredHeight - topOffset - bottomOffset;
      const gap = 40;
      const gridHeight = (availableHeight - (gridCount - 1) * gap) / gridCount;

      this.yAxesList.forEach((axisInfo, index) => {
        const topPos = topOffset + index * (gridHeight + gap);
        grids.push({
          id: axisInfo.id,
          top: topPos,
          height: gridHeight,
          left: '2%',
          right: '2%',
          containLabel: true
        });
        xAxes.push({
          gridIndex: index,
          type: 'time',
          boundaryGap: false,
          splitLine: { show: true, lineStyle: { color: '#dcdfe6', type: 'solid' } },
          axisLabel: {
            show: index === gridCount - 1,
          },
          axisTick: { show: index === gridCount - 1 },
          axisPointer: {
            label: {
              formatter: function (params) {
                let d = new Date(params.value);
                if (isNaN(d.getTime())) return params.value;
                let month = String(d.getMonth() + 1).padStart(2, '0');
                let date = String(d.getDate()).padStart(2, '0');
                let hours = String(d.getHours()).padStart(2, '0');
                let minutes = String(d.getMinutes()).padStart(2, '0');
                return `${month}-${date} ${hours}:${minutes}`;
              }
            }
          }
        });
        yAxes.push({
          gridIndex: index,
          name: axisInfo.name,
          type: 'value',
          scale: true,
          splitLine: { show: true, lineStyle: { color: '#ebeef5', type: 'dashed' } }
        });

        dataZoomXIndices.push(index);
      });

      const baseOption = {
        title: { text: '', left: 'left', top: 5, textStyle: { color: '#333' } },
        tooltip: {
          trigger: 'axis',
          axisPointer: {
            type: 'cross',
            snap: true,
            crossStyle: {
              type: 'dashed',
              color: '#909399',
              width: 1
            },
            label: {
              backgroundColor: '#409EFF'
            }
          },
          formatter: (params) => {
            if (!params || params.length === 0) return '';
            const d = new Date(params[0].value[0]);
            const timeDisplay = isNaN(d.getTime()) ? params[0].value[0] :
              `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')} ${String(d.getHours()).padStart(2, '0')}:${String(d.getMinutes()).padStart(2, '0')}`;

            let html = `<div style="font-weight:bold;margin-bottom:5px;">${timeDisplay}</div>`;
            params.forEach(p => {
              const val = p.value[1] !== undefined && p.value[1] !== null ? p.value[1] : '-';
              html += `<div style="display:flex; justify-content:space-between; margin-top:3px;">
                         <span>${p.marker} ${p.seriesName}</span>
                         <span style="font-weight:bold; color:#409EFF; margin-left:15px;">${val}</span>
                       </div>`;
            });
            return html;
          }
        },
        legend: { data: [], type: 'scroll', top: 5 },
        grid: grids,
        xAxis: xAxes,
        yAxis: yAxes,
        series: [],
        dataZoom: [
          {
            type: 'slider',
            show: true,
            xAxisIndex: dataZoomXIndices,
            start: 0,
            end: 100,
            bottom: 10,
            height: 35,
            brushSelect: false
          },
          {
            type: 'inside',
            xAxisIndex: dataZoomXIndices,
            start: 0,
            end: 100
          }
        ]
      };

      if (!this.visibleColumnProps || this.visibleColumnProps.length === 0) {
        return;
      }
      if (!rows || rows.length === 0) {
        return;
      }

      const seriesMap = new Map();

      rows.forEach(item => {
        let timestamp = new Date(String(item.fullTime).replace(/-/g, '/')).getTime();
        if (isNaN(timestamp)) return;

        this.visibleColumnProps.forEach(propKey => {
          const typeId = propKey.replace('type_', '');
          const typeLabel = this.DictLabel(this.al_data_type, typeId) || typeId;
          const seriesName = `${typeLabel}`;
          const targetAxisId = this.paramAxisMapping[propKey] || this.yAxesList[0].id;
          let gridIndex = this.yAxesList.findIndex(a => a.id === targetAxisId);
          if (gridIndex === -1) gridIndex = 0;

          if (!seriesMap.has(seriesName)) {
            seriesMap.set(seriesName, {
              name: seriesName,
              type: 'line',
              xAxisIndex: gridIndex,
              yAxisIndex: gridIndex,
              smooth: true,
              connectNulls: true,
              showSymbol: true,
              showAllSymbol: true,
              itemStyle: { borderWidth: 1.5, opacity: 1 },
              emphasis: {
                scale: 2,
                focus: 'none'
              },
              blur: {
                itemStyle: { opacity: 1 },
                lineStyle: { opacity: 1 }
              },
              data: []
            });
          }
          if (item[propKey] !== undefined && item[propKey] !== null) {
            const isAlarm = Boolean(item[`${propKey}_alarm`]);
            seriesMap.get(seriesName).data.push({
              value: [timestamp, item[propKey]],
              alarm: isAlarm,
              itemStyle: isAlarm
                ? { color: '#f56c6c', borderColor: '#ffffff', borderWidth: 2, shadowBlur: 8, shadowColor: 'rgba(245,108,108,.75)' }
                : undefined,
              symbolSize: isAlarm ? 10 : 5
            });
          }
        });
      });

      const series = [];
      const legendData = [];

      seriesMap.forEach((val, key) => {
        legendData.push(key);
        val.data.sort((a, b) => a.value[0] - b.value[0]);
        series.push(val);
      });

      baseOption.legend.data = legendData;
      baseOption.series = series;

      if (keepState) delete baseOption.dataZoom;
      this.chartInstance.setOption(baseOption, !keepState);
    },


    handleSyncData() {
      if (!this.canShowContent) return;
      this.getList();
      this.handleChartLogic();
      this.$modal.msgSuccess("数据已同步");
    },

    resetQuery() {
      const range = this.getFormattedRangeByDays(1);
      this.startDate = range[0];
      this.endDate = range[1];
      this.customRangeDays = 3;
      this.selectedDept = null;
      this.selectedDeptName = '';
      this.availableStations = [];
      this.selectedStation = null;
      this.availableGateways = [];
      this.selectedGateway = null;

      this.resetForm("queryForm");

      this.showData = false;
      this.dataList = [];
      this.pivotedDataList = [];
      this.visibleColumnProps = [];
      this.isColumnCheckAll = false;
      if (this.chartInstance) {
        this.chartInstance.dispose();
        this.chartInstance = null;
      }
    },

    processPivotData(rows) {
      if (!rows || rows.length === 0) {
        this.pivotedDataList = [];
        return;
      }

      const groupedData = new Map();

      rows.forEach(item => {
        let shortTime = item.dataTime;
        if (shortTime && shortTime.length >= 5) {
          shortTime = shortTime.substring(0, 5);
        }

        const dateStr = this.parseTime(item.dataDate, '{y}-{m}-{d}');
        const timeKey = `${dateStr} ${shortTime}_${item.gatewayId}`;

        if (!groupedData.has(timeKey)) {
          const stationName = item.stationName || '-';
          groupedData.set(timeKey, {
            fullTime: `${dateStr} ${shortTime}`,
            stationName: stationName,
            gatewayName: item.gatewayName,
            originalId: item.gatewayId,
            rawIds: []
          });
        }

        const rowObj = groupedData.get(timeKey);
        rowObj.rawIds.push(item.dataId);

        const propKey = `type_${item.dataType}`;
        rowObj[propKey] = item.value;
        rowObj[`${propKey}_alarm`] = Boolean(item.alarmStatus);
        rowObj[`${propKey}_alarmMessage`] = item.alarmMessage || '';
      });

      const finalArray = Array.from(groupedData.values());

      finalArray.sort((a, b) => {
        const timeCompare = b.fullTime.localeCompare(a.fullTime);
        if (timeCompare !== 0) return timeCompare;
        return (a.gatewayName || '').localeCompare(b.gatewayName || '');
      });
      this.pivotedDataList = Object.freeze(finalArray);
    },

    cancel() {
      this.open = false
      this.reset()
    },
    reset() {
      this.form = {
        dataId: null,
        sensorId: null,
        gatewayId: null,
        dataDate: null,
        dataTime: null,
        value: null,
        alarmThreshold: null,
        alarmSmsSent: null,
        dataType: null,
        dataUnit: null,
        delFlag: null,
        createTime: null,
        updateTime: null,
        remark: null
      }
      this.resetForm("form")
    },

    handleSelectionChange(selection) {
      this.ids = selection.map(item => item.dataId)
      this.single = selection.length !== 1
      this.multiple = !selection.length
    },
    handleAdd() {
      this.reset()
      this.open = true
      this.title = "添加数据"
    },
    handleUpdate(row) {
      this.reset()
      const dataId = row.dataId || this.ids
      getData(dataId).then(response => {
        this.form = response.data
        this.open = true
        this.title = "修改数据"
      })
    },
    handleView(row) {
      this.reset()
      const dataId = row.dataId || this.ids
      getData(dataId).then(response => {
        this.form = response.data
        this.openView = true
      })
    },
    submitForm() {
      this.$refs["form"].validate(valid => {
        if (valid) {
          if (this.form.dataId != null) {
            updateData(this.form).then(response => {
              this.$modal.msgSuccess("修改成功")
              this.open = false
              this.getList()
            })
          } else {
            addData(this.form).then(response => {
              this.$modal.msgSuccess("新增成功")
              this.open = false
              this.getList()
            })
          }
        }
      })
    },
    handleDelete(row) {
      const dataIds = row.dataId || this.ids
      this.$modal.confirm('是否确认删除此条传感器数据？').then(function () {
        return delData(dataIds)
      }).then(() => {
        this.getList()
        this.$modal.msgSuccess("删除成功")
      }).catch(() => { })
    },

    handleExport() {
      if (this.startDate && this.endDate) {
        this.exportDateRange = [this.startDate, this.endDate];
      } else {
        this.exportDateRange = this.getFormattedRangeByDays(1);
      }
      this.exportCustomRangeDays = this.customRangeDays || 1;

      this.exportForm = {
        stationName: null,
        gatewayId: null,
        sensorIds: [],
        selectedTypes: []
      };

      this.exportStationOptions = this.stationOptions;
      this.exportGatewayOptions = [];
      this.exportSensorOptions = [];
      this.exportAvailableTypes = [];

      this.isExportIndeterminate = false;
      this.isExportCheckAll = false;

      if (this.queryParams.stationName) {
        this.exportForm.stationName = this.queryParams.stationName;
        this.handleExportStationChange(this.exportForm.stationName);
      } else {
        this.$nextTick(() => {
          this.autoCheckParams();
        });
      }

      this.exportOpen = true;
    },

    handleExportStationChange(stationName) {
      this.exportForm.gatewayId = null;
      this.exportForm.sensorIds = [];
      this.exportGatewayOptions = [];
      this.exportSensorOptions = [];

      if (stationName) {
        const station = this.stationOptions.find(s => s.stationName === stationName);
        if (station) {
          listAllGateway({ stationId: station.stationId }).then(res => {
            this.exportGatewayOptions = res.data || res.rows || [];
          });
        }
      }

      this.autoCheckParams();
    },

    handleExportGatewayChange(gatewayId) {
      this.exportForm.sensorIds = [];
      this.exportSensorOptions = [];

      if (gatewayId) {
        listSensor({ gatewayId: gatewayId, pageNum: 1, pageSize: 10000 }).then(res => {
          this.exportSensorOptions = res.rows;
        });
      }

      this.autoCheckParams();
    },

    handleExportSensorChange(sensorIds) {
      this.autoCheckParams(true);
    },
    async autoCheckParams(autoCheck = false) {
      if (!this.exportForm.stationName && !this.exportForm.gatewayId &&
        (!this.exportForm.sensorIds || this.exportForm.sensorIds.length === 0)) {
        this.exportAvailableTypes = [];
        this.exportForm.selectedTypes = [];
        this.updateExportCheckState();
        return;
      }

      this.exportDataLoading = true;
      this.exportLoadingText = "正在分析该时间段内包含的参数，请稍候...";

      this.exportAvailableTypes = [];
      this.exportForm.selectedTypes = [];

      try {
        const promises = [];
        const foundTypeSet = new Set();
        if (this.exportForm.sensorIds && this.exportForm.sensorIds.length > 0) {
          this.exportForm.sensorIds.forEach(id => {
            const p = this.queryOneSensorParams(id).then(types => {
              types.forEach(t => foundTypeSet.add(t));
            });
            promises.push(p);
          });
        }
        else {
          const params = {
            pageNum: 1,
            pageSize: 2000,
            orderByColumn: 'createTime',
            isAsc: 'desc',
            stationName: this.exportForm.stationName,
            gatewayId: this.exportForm.gatewayId
          };

          if (this.exportDateRange && this.exportDateRange.length === 2) {
            params.params = {
              beginTime: this.exportDateRange[0],
              endTime: this.exportDateRange[1]
            };
          }

          const p = listData(params).then(res => {
            const rows = res.rows || [];
            rows.forEach(r => foundTypeSet.add(String(r.dataType)));
          });
          promises.push(p);
        }

        await Promise.all(promises);
        const availableList = [];
        this.al_data_type.forEach(dict => {
          if (foundTypeSet.has(String(dict.dictValue))) {
            availableList.push(dict);
          }
        });

        this.exportAvailableTypes = availableList;
        this.exportForm.selectedTypes = availableList.map(d => d.dictValue);

        this.updateExportCheckState();

      } catch (error) {
        console.error("参数分析失败", error);
        this.$modal.msgError("参数分析失败：" + error);
      } finally {
        this.exportDataLoading = false;
      }
    },

    queryOneSensorParams(sensorId) {
      return new Promise((resolve) => {
        const params = {
          pageNum: 1,
          pageSize: 2000,
          orderByColumn: 'createTime',
          isAsc: 'desc',
          sensorId: sensorId
        };

        if (this.exportDateRange && this.exportDateRange.length === 2) {
          params.params = {
            beginTime: this.exportDateRange[0],
            endTime: this.exportDateRange[1]
          };
        }

        listData(params).then(res => {
          const types = new Set();
          if (res.rows) {
            res.rows.forEach(r => types.add(String(r.dataType)));
          }
          resolve(types);
        }).catch(() => {
          resolve(new Set());
        });
      });
    },

    updateExportCheckState() {
      const checkedCount = this.exportForm.selectedTypes.length;
      const totalCount = this.exportAvailableTypes.length;
      this.isExportCheckAll = totalCount > 0 && checkedCount === totalCount;
      this.isExportIndeterminate = checkedCount > 0 && checkedCount < totalCount;
    },

    async confirmExport() {
      if (!this.exportDateRange || this.exportDateRange.length !== 2) {
        this.$modal.msgError("请先选择导出数据的起始时间和结束时间");
        return;
      }

      this.exportDataLoading = true;
      this.exportLoadingText = "正在准备导出，请稍候...";

      const exportParams = {
        pageNum: 1,
        pageSize: 5000,
        params: {
          beginTime: this.exportDateRange[0],
          endTime: this.exportDateRange[1]
        },
        stationName: this.exportForm.stationName,
        gatewayId: this.exportForm.gatewayId
      };

      let allRows = [];
      let currentPage = 1;
      let hasMore = true;
      const MAX_LIMIT = 100000;

      try {
        while (hasMore && allRows.length < MAX_LIMIT) {
          this.exportLoadingText = `正在分批拉取数据，请耐心等待...`;

          exportParams.pageNum = currentPage;
          const response = await listData(exportParams);

          if (!response.rows || response.rows.length === 0) {
            hasMore = false;
            break;
          }

          allRows = allRows.concat(response.rows);

          if (response.rows.length < exportParams.pageSize) {
            hasMore = false;
          }

          currentPage++;
        }

        if (allRows.length === 0) {
          this.$modal.msgWarning("该时间段内没有数据可导出");
          this.exportDataLoading = false;
          return;
        }

        this.exportLoadingText = "正在生成Excel文件...";
        const XLSX = await import("xlsx");

        const groupedData = new Map();
        const dynamicHeaderSet = new Set();

        const selectedTypeSet = new Set(this.exportForm.selectedTypes.map(String));

        allRows.forEach(item => {
          if (selectedTypeSet.size > 0 && !selectedTypeSet.has(String(item.dataType))) {
            return;
          }

          let shortTime = item.dataTime;
          if (shortTime && shortTime.length >= 5) shortTime = shortTime.substring(0, 5);
          const dateStr = this.parseTime(item.dataDate, '{y}-{m}-{d}');
          const timeKey = `${dateStr} ${shortTime}_${item.gatewayId}`;

          if (!groupedData.has(timeKey)) {
            groupedData.set(timeKey, {
              "日期": `${dateStr} ${shortTime}`,
              "监测站点": item.stationName || '-',
              "网关设备": item.gatewayName,
              "网关ID": item.gatewayId
            });
          }
          const rowObj = groupedData.get(timeKey);

          const typeLabel = this.DictLabel(this.al_data_type, item.dataType) || item.dataType;
          const unitLabel = this.DictLabel(this.al_data_unit, item.dataUnit) || '';
          const headerLabel = unitLabel ? `${typeLabel}(${unitLabel})` : typeLabel;

          const finalValue = formatSensorValue(item.value, item.dataType);

          rowObj[headerLabel] = finalValue;

          dynamicHeaderSet.add(headerLabel);
        });

        if (groupedData.size === 0) {
          this.$modal.msgWarning("所选条件下无数据");
          this.exportDataLoading = false;
          return;
        }

        const exportList = Array.from(groupedData.values());
        exportList.sort((a, b) => b["日期"].localeCompare(a["日期"]));

        const sortedDynamicHeaders = Array.from(dynamicHeaderSet).sort((labelA, labelB) => {
          let dictA = this.al_data_type.find(d => labelA === d.dictLabel);
          if (!dictA) dictA = this.al_data_type.find(d => labelA.includes(d.dictLabel));

          let dictB = this.al_data_type.find(d => labelB === d.dictLabel);
          if (!dictB) dictB = this.al_data_type.find(d => labelB.includes(d.dictLabel));

          const sortA = dictA ? parseInt(dictA.dictSort || 0) : 9999;
          const sortB = dictB ? parseInt(dictB.dictSort || 0) : 9999;

          if (sortA !== sortB) return sortA - sortB;
          return labelA.localeCompare(labelB, 'zh-CN');
        });

        const finalHeaders = ["日期", "监测站点", "网关设备", "网关ID", ...sortedDynamicHeaders];

        const wb = XLSX.utils.book_new();
        const ws = XLSX.utils.json_to_sheet(exportList, { header: finalHeaders });

        ws['!cols'] = [{ wch: 20 }, { wch: 15 }, { wch: 15 }, { wch: 10 }];

        XLSX.utils.book_append_sheet(wb, ws, "监测数据");
        const wbout = XLSX.write(wb, { bookType: "xlsx", bookSST: true, type: "array" });

        let fileNamePrefix = "监测数据";
        if (this.exportForm.gatewayId) {
          const gw = this.exportGatewayOptions.find(g => g.gatewayId === this.exportForm.gatewayId);
          if (gw) fileNamePrefix = gw.gatewayName;
        } else if (this.exportForm.stationName) {
          fileNamePrefix = this.exportForm.stationName;
        }

        const startDateStr = this.exportDateRange[0].substring(0, 10);
        const endDateStr = this.exportDateRange[1].substring(0, 10);
        const finalFileName = `${fileNamePrefix}-${startDateStr}-${endDateStr}.xlsx`;

        FileSaver.saveAs(
          new Blob([wbout], { type: "application/octet-stream" }),
          finalFileName
        );
        this.$modal.msgSuccess(`导出成功，共 ${exportList.length} 条记录`);
        this.exportOpen = false;

      } catch (err) {
        console.error(err);
        this.$modal.msgError("导出失败：" + err);
      } finally {
        this.exportDataLoading = false;
        this.exportLoading = false;
      }
    },

    DictLabel(dicts, value) {
      return selectDictLabel(dicts, value)
    },

    openYAxisConfig() {
      if (this.visibleColumnProps.length === 0) {
        this.$modal.msgWarning("请先在上方【显示参数】中勾选需要展示的参数");
        return;
      }
      this.filteredDynamicColumns.forEach(col => {
        if (!this.paramAxisMapping[col.prop]) {
          this.paramAxisMapping[col.prop] = this.yAxesList[0].id;
        }
      });
      this.yAxisConfigOpen = true;
    },

    addYAxis() {
      this.yAxesList.push({
        id: 'axis_' + new Date().getTime(),
        name: '独立图表区 ' + (this.yAxesList.length + 1)
      });
    },

    removeYAxis(index) {
      const removedId = this.yAxesList[index].id;
      this.yAxesList.splice(index, 1);
      Object.keys(this.paramAxisMapping).forEach(key => {
        if (this.paramAxisMapping[key] === removedId) {
          this.paramAxisMapping[key] = this.yAxesList[0].id;
        }
      });
    },

    saveYAxisConfig() {
      this.yAxisConfigOpen = false;
      if (this.chartDataCache && this.chartDataCache.length > 0) {
        const pivotRows = this.convertRawToPivot(this.chartDataCache);
        this.updateChart(pivotRows, false);
      }
    },
    handleManualQuery() {
      if (!this.selectedGateway) {
        this.$modal.msgWarning("请先选择所属部门、监测站点和网关设备，再进行查询！");
        return;
      }
      if (!this.startDate || !this.endDate) {
        this.$modal.msgWarning("请选择完整的开始和结束日期！");
        return;
      }
      this.handleQuery();
    },
    applyQuickDaysAndQuery() {
      if (!this.selectedGateway) {
        this.$modal.msgWarning("请先选择所属部门、监测站点和网关设备，再进行查询！");
        return;
      }
      const validDays = Math.max(1, Number(this.customRangeDays) || 1);
      const range = this.getFormattedRangeByDays(validDays);
      this.startDate = range[0];
      this.endDate = range[1];
      this.handleQuery(); 
    },
  }
}
</script>

<style scoped>

.filter-container-column {
  background: #ffffff;
  border-radius: 8px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.05);
  padding: 15px 20px;
  margin-bottom: 15px;
  display: flex;
  flex-direction: column;
  gap: 15px;
}


.filter-row {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
}


.top-row {
  justify-content: flex-start;
  gap: 20px;
  width: 100%;
}

.flex-item {
  flex: 1;
  
  min-width: 300px;
}


.narrow-flex-item {
  flex: 1;
  min-width: 200px;
  max-width: 220px;
}


.dept-select-btn {
  text-align: left;
  padding-left: 15px;
  
  overflow: hidden; 
}


.dept-select-btn :deep(> span) {
  display: flex;
  align-items: center;
  width: 100%;
  overflow: hidden; 
}


.dept-name-text {
  flex: 1;
  min-width: 0; 
  overflow: hidden; 
  white-space: nowrap; 
  text-overflow: ellipsis; 
  display: block; 
}

.full-width-input {
  width: 100% !important;
}

.date-range-panel {
  display: flex;
  flex-direction: column;
  gap: 8px;
  flex: 1;
  min-width: 0;
}

.date-range-actions {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
}

.quick-range-label,
.quick-range-unit {
  font-size: 12px;
  color: #606266;
  white-space: nowrap;
}

.quick-days-input {
  width: 110px;
}

.custom-interval-input {
  width: 120px;
}

.interval-unit {
  font-size: 12px;
  color: #606266;
  margin-left: 8px;
  white-space: nowrap;
}

.export-date-range-panel {
  width: 100%;
}

.export-date-actions {
  margin-top: 4px;
}


.bottom-row {
  justify-content: space-between;
  border-top: 1px solid #f0f2f5;
  padding-top: 15px;
}

.filter-item {
  display: flex;
  align-items: center;
}

.filter-label {
  font-size: 14px;
  color: #606266;
  margin-right: 12px;
  font-weight: 500;
  white-space: nowrap;
}


.action-group {
  display: flex;
  gap: 12px;
}

.view-group {
  display: flex;
  align-items: center;
  gap: 15px;
}

.large-btn {
  
  min-width: 90px;
}


.default-time-tip {
  font-size: 12px;
  color: #ec8200;
  
  margin-left: 10px;
  font-weight: bold;
  display: flex;
  align-items: center;
  white-space: nowrap;
}

.default-time-tip i {
  margin-right: 3px;
}


.chart-wrapper {
  background: #ffffff;
  padding: 15px;
  margin-bottom: 15px;
  border-radius: 8px;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.05);
  position: relative;
  width: 100%;
}

.chart-loading-mask {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: rgba(255, 255, 255, 0.85);
  z-index: 10;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  color: #409EFF;
}


.common-table,
.pivot-table {
  border-radius: 4px;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.05);
}

.normal-value {
  color: #409eff;
  font-weight: bold;
}

.alarm-value {
  display: inline-block;
  min-width: 62px;
  padding: 3px 8px;
  color: #f56c6c;
  font-weight: bold;
  background: #fef0f0;
  border: 1px solid #fab6b6;
  border-radius: 4px;
  box-shadow: 0 0 0 2px rgba(245, 108, 108, .08);
}

.pivot-table-wrapper {
  width: 100%;
}

.pivot-top-scrollbar {
  overflow-x: scroll;
  overflow-y: hidden;
  margin-bottom: 10px;
  height: 18px;
  background: #f5f7fa;
  border: 1px solid #ebeef5;
  border-radius: 9px;
}

.pivot-top-scrollbar-inner {
  height: 2px;
}

.pivot-top-scrollbar::-webkit-scrollbar {
  height: 14px;
}

.pivot-top-scrollbar::-webkit-scrollbar-thumb {
  background: #c0c4cc;
  border-radius: 6px;
}

.column-drag-card {
  display: flex;
  align-items: center;
  gap: 8px;
}

.column-drag-handle {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 28px;
  height: 36px;
  color: #909399;
  cursor: move;
  border: 1px dashed #dcdfe6;
  border-radius: 6px;
  background: #f8fafc;
  flex-shrink: 0;
}

.column-drag-handle:hover {
  color: #409EFF;
  border-color: #409EFF;
  background: #ecf5ff;
}

.column-drag-ghost {
  opacity: 0.65;
}

.pivot-top-scrollbar::-webkit-scrollbar-track {
  background: #f5f7fa;
  border-radius: 6px;
}

.pivot-table ::v-deep .el-table__body-wrapper {
  overflow-y: auto !important;
  overflow-x: auto;
}


.column-checkbox-wrapper {
  max-height: 280px;
  overflow-y: auto;
}


.stylish-popover {
  display: flex;
  flex-direction: column;
  max-height: 400px;
}

.popover-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 15px;
  border-bottom: 1px solid #ebeef5;
  background-color: #f8f9fb;
}

.header-left {
  display: flex;
  flex-direction: column;
}

.header-title {
  font-size: 14px;
  font-weight: 600;
  color: #303133;
}

.header-desc {
  font-size: 12px;
  color: #909399;
  margin-top: 4px;
}

.popover-body {
  padding: 15px;
  overflow-y: auto;
  max-height: 320px;
}

.checkbox-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
}

.grid-item {
  width: 100%;
  min-width: 0;
  overflow: hidden;
}

.grid-item :deep(.fixed-card-checkbox.is-bordered) {
  width: 100%;
  margin-right: 0;
  height: 36px;
  padding: 0 12px;
  display: flex;
  align-items: center;
  border-radius: 4px;
  transition: all 0.3s;
  box-sizing: border-box;
  background: #fff;
  border: 1px solid #dcdfe6;
}

.grid-item :deep(.el-checkbox__label) {
  flex: 1;
  overflow: hidden;
  padding-left: 8px;
  font-size: 13px;
  line-height: 36px;
  display: flex;
  align-items: center;
}

.checkbox-label-text {
  display: inline-block;
  width: 100%;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  vertical-align: middle;
}

.grid-item :deep(.fixed-card-checkbox.is-bordered:hover) {
  background-color: #f0f7ff;
  border-color: #409EFF;
}

.grid-item :deep(.fixed-card-checkbox.is-bordered.is-checked) {
  background-color: #ecf5ff;
  border-color: #409EFF;
}

.empty-params {
  text-align: center;
  padding: 40px 0;
  color: #909399;
}

.loading-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10px;
  color: #409EFF;
}

.no-data-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  font-size: 13px;
}

.no-data-state i {
  font-size: 24px;
  color: #dcdfe6;
}

.empty-state-container {
  background: #fff;
  padding: 40px 0;
  border-radius: 8px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.05);
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 400px;
}

.empty-tip-text {
  text-align: center;
  color: #606266;
}

.empty-tip-text h3 {
  margin-bottom: 15px;
  color: #303133;
}

.empty-tip-text p {
  margin: 5px 0;
  font-size: 14px;
  color: #909399;
}


.device-wrapper :deep(.el-cascader__tags) {
  flex-wrap: nowrap !important;
  
  overflow: hidden;
  
}

@media (max-width: 768px) {
  .date-range-actions {
    align-items: stretch;
  }

  .quick-days-input {
    width: 100%;
  }
}


.standalone-progress {
  background: #ffffff;
  padding: 15px 20px;
  border-radius: 8px;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.05);
  margin-bottom: 15px;
  border: 1px solid #ebeef5;
}

.progress-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
  font-size: 14px;
  font-weight: bold;
  color: #303133;
}

.progress-hint {
  font-size: 12px;
  color: #909399;
  font-weight: normal;
}
</style>
