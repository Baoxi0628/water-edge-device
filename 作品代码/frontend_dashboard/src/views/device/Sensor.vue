<template>
  <div class="app-container">
    <el-form :model="queryParams" ref="queryForm" size="small" :inline="true" v-show="showSearch" label-width="110px">
      <el-form-item label="设备名称" prop="sensorName">
        <el-input v-model="queryParams.sensorName" placeholder="请输入设备名称" clearable
          @keyup.enter.native="handleQuery" />
      </el-form-item>

      <el-form-item label="所属网关" prop="gatewayId">
        <el-select v-model="queryParams.gatewayId" placeholder="请选择网关" clearable filterable @change="handleQuery">
          <el-option v-for="item in gatewayList" :key="item.gatewayId" :label="item.gatewayName"
            :value="item.gatewayId" />
        </el-select>
      </el-form-item>

      <el-form-item>
        <el-button type="primary" icon="el-icon-search" size="mini" @click="handleQuery">搜索</el-button>
        <el-button icon="el-icon-refresh" size="mini" @click="resetQuery">重置</el-button>
      </el-form-item>
    </el-form>

    <el-row :gutter="10" class="mb8">
      <el-col :span="1.5">
        <el-button type="primary" plain icon="el-icon-plus" size="mini" @click="handleAdd"
          v-hasPermi="['aulibrain:sensor:add']">新增</el-button>
      </el-col>
      <el-col :span="1.5">
        <el-button type="success" plain icon="el-icon-edit" size="mini" :disabled="single" @click="handleUpdate"
          v-hasPermi="['aulibrain:sensor:edit']">修改</el-button>
      </el-col>
      <el-col :span="1.5">
        <el-button type="danger" plain icon="el-icon-delete" size="mini" :disabled="multiple" @click="handleDelete"
          v-hasPermi="['aulibrain:sensor:remove']">删除</el-button>
      </el-col>
      <el-col :span="1.5">
        <el-button type="warning" plain icon="el-icon-download" size="mini" @click="handleExport"
          v-hasPermi="['aulibrain:sensor:export']">导出</el-button>
      </el-col>
      <right-toolbar v-model:showSearch="showSearch" @queryTable="getList"></right-toolbar>
    </el-row>

    <el-table v-loading="loading" :data="sensorList" @selection-change="handleSelectionChange">
      <el-table-column type="selection" width="55" align="center" />

      <el-table-column label="设备名称" align="center" prop="sensorName" min-width="150" show-overflow-tooltip />
      <el-table-column label="所属网关" align="center" prop="gatewayName" min-width="150" show-overflow-tooltip />
      

      <el-table-column label="最后更新时间" align="center" prop="updateTime" width="160" show-overflow-tooltip>
        <template v-slot="scope">
          <span>{{ parseTime(scope.row.updateTime, '{y}-{m}-{d} {h}:{i}:{s}') }}</span>
        </template>
      </el-table-column>

      <el-table-column label="备注" align="center" prop="remark" min-width="120" show-overflow-tooltip />

      <el-table-column label="操作" align="center" class-name="small-padding fixed-width" width="320">
        <template v-slot="scope">
          <div class="op-actions">
            <el-button
              v-if="canConfigParam(scope.row)"
              size="mini"
              type="text"
              icon="el-icon-setting"
              v-hasPermi="['aulibrain:sensor:edit']"
              @click="handleParamConfig(scope.row)"
            >参数配置</el-button>

            <el-button size="mini" type="text" icon="el-icon-view" @click="handleView(scope.row)"
              v-hasPermi="['aulibrain:sensor:query']">详情</el-button>

            <el-button size="mini" type="text" icon="el-icon-edit" @click="handleUpdate(scope.row)"
              v-hasPermi="['aulibrain:sensor:edit']" style="margin-left: 0px;">修改</el-button>

            <el-button size="mini" type="text" icon="el-icon-delete" @click="handleDelete(scope.row)"
              v-hasPermi="['aulibrain:sensor:remove']" style="margin-left: 0px;">删除</el-button>
          </div>
        </template>
      </el-table-column>
    </el-table>

    <pagination v-show="total > 0" :total="total" v-model:page="queryParams.pageNum"
      v-model:limit="queryParams.pageSize" @pagination="getList" />

    <el-dialog :title="title" v-model="open" width="600px" append-to-body>
      <el-form ref="form" :model="form" :rules="rules" label-width="130px">
        <el-form-item label="所属网关" prop="gatewayId">
          <el-select v-model="form.gatewayId" placeholder="请选择所属网关" style="width: 100%">
            <el-option v-for="item in gatewayList" :key="item.gatewayId" :label="item.gatewayName"
              :value="item.gatewayId"></el-option>
          </el-select>
        </el-form-item>
        <el-form-item label="设备名称" prop="sensorName">
          <el-input v-model="form.sensorName" placeholder="请输入设备名称" />
        </el-form-item>
        
        

        <el-form-item label="备注" prop="remark">
          <el-input v-model="form.remark" type="textarea" placeholder="请输入内容" />
        </el-form-item>
      </el-form>
      <div slot="footer" class="dialog-footer">
        <el-button type="primary" @click="submitForm">确 定</el-button>
        <el-button @click="cancel">取 消</el-button>
      </div>
    </el-dialog>

    <el-dialog title="设备详细信息" v-model="openView" width="700px" append-to-body>
      <el-descriptions border :column="2" label-width="120px">
        <el-descriptions-item label="设备名称">
          {{ form.sensorName }}
        </el-descriptions-item>

        <el-descriptions-item label="所属网关">
          {{ form.gatewayName }}
        </el-descriptions-item>

        

        <el-descriptions-item label="最后更新时间" :span="2">
          {{ parseTime(form.updateTime, '{y}-{m}-{d} {h}:{i}:{s}') }}
        </el-descriptions-item>

        <el-descriptions-item label="备注" :span="2">
          {{ form.remark }}
        </el-descriptions-item>
      </el-descriptions>

      <div slot="footer" class="dialog-footer" style="text-align: center; margin-top: 20px;">
        <el-button type="primary" @click="openView = false">关 闭</el-button>
      </div>
    </el-dialog>

  </div>
</template>

<script>
import { listSensor, getSensor, delSensor, addSensor, updateSensor } from "@/api/aulibrain/sensor"
import { listAllGateway } from "@/api/aulibrain/gateway"
import useUserStore from '@/store/modules/user'
import { getGatewayParamConfigJsonBySensor, saveGatewayParamConfigJson } from '@/api/aulibrain/gateway-param-config'

export default {
  name: "Sensor",
  data() {
    return {
      loading: true,
      ids: [],
      single: true,
      multiple: true,
      showSearch: true,
      total: 0,
      sensorList: [],
      gatewayList: [],
      title: "",
      open: false,
      openView: false,
      queryParams: {
        pageNum: 1,
        pageSize: 10,
        sensorName: null,
        gatewayId: null,
        deptId: null,
        stationId: null,
        customerId: null
      },
      form: {
      },
      rules: {
        gatewayId: [
          { required: true, message: "所属网关不能为空", trigger: "change" }
        ],
        sensorName: [
          { required: true, message: "设备名称不能为空", trigger: "blur" }
        ],
        sourceType: [
          { required: true, message: "设备接入类型不能为空", trigger: "change" }
        ],
      },
      sourceTypeOptions: [
        { label: '普通设备', value: 'NORMAL' },
        { label: 'CR350', value: 'CR350' },
        { label: '四信', value: 'SIXIN' }
      ]
    }
  },
  created() {
    this.getList()
    this.getGatewayList(false)
  },
  methods: {
    
    getList() {
      this.loading = true;
      listSensor(this.queryParams).then(response => {
        this.sensorList = response.rows;
        this.total = response.total;
        this.loading = false
      }).catch(() => {
        this.loading = false;
      })
    },

    
    getGatewayList(withLoading = true) {
      if (withLoading) {
        this.loading = true
      }
      listAllGateway(this.queryParams).then(response => {
        this.gatewayList = response.rows
        if (withLoading) {
          this.loading = false
        }
      }).catch(() => {
        if (withLoading) {
          this.loading = false
        }
      })
    },
    getSourceTypeLabel(row) {
      const sourceType = String(row.sourceType || '').toUpperCase()
      if (sourceType === 'CR350') return 'CR350'
      if (sourceType === 'SIXIN') return '四信'
      if (sourceType === 'NORMAL') return '普通设备'

      const text = `${row.sensorModel || ''}${row.remark || ''}${row.sensorName || ''}`
      if (text.includes('四信')) return '四信'
      if (text.includes('CR350')) return 'CR350'
      return '普通设备'
    },
    normalizeSourceTypeCode(row) {
      const sourceType = String((row && row.sourceType) || '').toUpperCase()
      if (sourceType === 'CR350') {
        return 'CR350'
      }
      if (sourceType === 'SIXIN' || sourceType === 'SIXUN' || sourceType === '四信') {
        return 'SIXIN'
      }
      if (sourceType === 'NORMAL' || sourceType === '自定义' || sourceType === 'CUSTOM') {
        return 'NORMAL'
      }
      const label = this.getSourceTypeLabel(row)
      return label === '四信' ? 'SIXIN' : (label === 'CR350' ? 'CR350' : 'NORMAL')
    },
    getParamConfigSourceTypeQuery(row) {
      const sourceType = this.normalizeSourceTypeCode(row)
      if (sourceType === 'SIXIN') {
        return '四信'
      }
      if (sourceType === 'CR350') {
        return 'CR350'
      }
      return '自定义'
    },
    canConfigParam(row) {
      const sourceType = this.normalizeSourceTypeCode(row)
      return sourceType === 'CR350' || sourceType === 'SIXIN' || sourceType === 'NORMAL'
    },
    toHexPadded(value, width) {
      if (value === null || value === undefined || value === '') {
        return ''
      }

      const text = String(value).trim()
      if (/^[0-9]+$/.test(text)) {
        return Number(text).toString(16).toUpperCase().padStart(width, '0')
      }

      if (/^[0-9A-Fa-f]+$/.test(text)) {
        return text.toUpperCase().padStart(width, '0')
      }

      return text
    },
    findGatewayById(gatewayId) {
      return this.gatewayList.find(item => String(item.gatewayId) === String(gatewayId)) || null
    },
    handleParamConfig(row) {
      if (!row || !row.gatewayId) {
        this.$modal.msgError('设备缺少所属网关，无法跳转参数配置')
        return
      }

      if (!this.canConfigParam(row)) {
        this.$modal.msgWarning('普通设备无需参数配置，仅 CR350/四信 设备支持参数配置')
        return
      }

      const gateway = this.findGatewayById(row.gatewayId)
      const gatewayDtu = row.gatewayDtu || (gateway ? gateway.gatewayDtu : '') || ''

      this.$router.push({
        path: '/aulibrain/transparent-param-config',
        query: {
          gatewayId: String(row.gatewayId),
          gatewayName: row.gatewayName || (gateway ? gateway.gatewayName : ''),
          gatewayDtu,
          sourceType: this.getParamConfigSourceTypeQuery(row),
          instrumentTypeCode: row.sensorSn || '',
          instrumentAddress: row.address || '',
          sensorId: row.sensorId ? String(row.sensorId) : '',
          sensorName: row.sensorName || ''
        }
      })
    },
    cancel() {
      this.open = false
      this.reset()
    },
    reset() {
      this.form = {
        sensorId: null,
        deptId: null,
        gatewayId: null,
        gatewayName: null,
        sensorName: null,
        sourceType: 'NORMAL',
        sensorSn: null,
        sensorModel: null,
        address: null,
        remark: null,
      }
      this.resetForm("form")
    },
    
    handleQuery() {
      this.queryParams.pageNum = 1
      this.getList()
    },
    
    resetQuery() {
      this.resetForm("queryForm")
      this.handleQuery()
    },
    handleSelectionChange(selection) {
      this.ids = selection.map(item => item.sensorId)
      this.single = selection.length !== 1
      this.multiple = !selection.length
    },
    
    handleAdd() {
      this.getGatewayList()
      this.reset()
      const userStore = useUserStore()
      this.form.deptId = userStore.deptId
      this.open = true
      this.title = "添加设备信息"
    },
    
    handleUpdate(row) {
      this.getGatewayList()
      this.reset()
      const sensorId = row.sensorId || this.ids
      getSensor(sensorId).then(response => {
        this.form = response.data
        this.open = true
        this.title = "修改设备信息"
      })
    },
    
    handleView(row) {
      this.reset()
      const sensorId = row.sensorId || this.ids
      getSensor(sensorId).then(response => {
        this.form = response.data
        this.openView = true
      })
    },
    
    submitForm() {
      this.$refs["form"].validate(valid => {
        if (valid) {
          const payload = {
            ...this.form,
            sourceType: this.form.sourceType || 'NORMAL',
            instrumentTypeCode: this.toHexPadded(this.form.sensorSn, 4),
            instrumentAddress: this.toHexPadded(this.form.address, 8)
          }

          if (this.form.sensorId != null) {
            updateSensor(payload).then(async response => {
              try {
                const configResp = await getGatewayParamConfigJsonBySensor(this.form.sensorId);
                
                if (configResp && configResp.data) {
                  let configData = configResp.data;
                  if (Array.isArray(configData)) {
                    configData = { params: configData };
                  }
                  if (payload.gatewayId) {
                    configData.gatewayId = payload.gatewayId;
                    const gwInfo = this.findGatewayById(payload.gatewayId);
                    if (gwInfo) {
                      configData.gatewayName = gwInfo.gatewayName;
                      configData.gatewayDtu = gwInfo.gatewayDtu;
                    }
                  }
                  configData.instrumentTypeCode = payload.instrumentTypeCode;
                  configData.instrumentAddress = payload.instrumentAddress;
                  if (Array.isArray(configData.params)) {
                    configData.params = configData.params.map(paramRow => {
                      return {
                        ...paramRow,
                        deviceName: payload.sensorName
                      };
                    });
                  }
                  await saveGatewayParamConfigJson(configData, {
                    gatewayName: configData.gatewayName || '',
                    gatewayDtu: configData.gatewayDtu || ''
                  });
}
              } catch (error) {
}

              this.$modal.msgSuccess("修改成功")
              this.open = false
              this.getList()
            })
          } else {
            addSensor(payload).then(response => {
              this.$modal.msgSuccess("新增成功")
              this.open = false
              this.getList()
            })
          }
        }
      })
    },
    
    handleDelete(row) {
      const sensorIds = row.sensorId || this.ids
      const sensorName = row.sensorName
      this.$modal.confirm('是否确认删除设备 “' + sensorName + '” 的数据？').then(function () {
        return delSensor(sensorIds)
      }).then(() => {
        this.getList()
        this.$modal.msgSuccess("删除成功")
      }).catch(() => { })
    },
    
    handleExport() {
      this.download('aulibrain/sensor/export', {
        ...this.queryParams
      }, `sensor_${new Date().getTime()}.xlsx`)
    }
  }
}
</script>

<style scoped>
.op-actions {
  white-space: nowrap;
}
</style>
