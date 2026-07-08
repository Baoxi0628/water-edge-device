<template>
  <div class="app-container">
    <el-form :model="queryParams" ref="queryForm" size="small" :inline="true" v-show="showSearch" label-width="110px">

      <el-form-item label="网关设备名称" prop="gatewayName">
        <el-input v-model="queryParams.gatewayName" placeholder="请输入网关设备名称" clearable
          @keyup.enter.native="handleQuery" />
      </el-form-item>

      
      <el-form-item>
        <el-button type="primary" icon="el-icon-search" size="mini" @click="handleQuery">搜索</el-button>
        <el-button icon="el-icon-refresh" size="mini" @click="resetQuery">重置</el-button>
        
        <el-button type="warning" icon="el-icon-refresh-right" size="mini" @click="refreshStatus">同步状态</el-button>
      </el-form-item>
    </el-form>

    <el-row :gutter="10" class="mb8">
      <el-col :span="1.5">
        <el-button type="primary" plain icon="el-icon-plus" size="mini" @click="handleAdd"
          v-hasPermi="['aulibrain:gateway:add']">新增</el-button>
      </el-col>
      <el-col :span="1.5">
        <el-button type="success" plain icon="el-icon-edit" size="mini" :disabled="single" @click="handleUpdate"
          v-hasPermi="['aulibrain:gateway:edit']">修改</el-button>
      </el-col>
      <el-col :span="1.5">
        <el-button type="danger" plain icon="el-icon-delete" size="mini" :disabled="multiple" @click="handleDelete"
          v-hasPermi="['aulibrain:gateway:remove']">删除</el-button>
      </el-col>
      <el-col :span="1.5">
        <el-button type="warning" plain icon="el-icon-download" size="mini" @click="handleExport"
          v-hasPermi="['aulibrain:gateway:export']">导出</el-button>
      </el-col>
      <right-toolbar v-model:showSearch="showSearch" @queryTable="getList"></right-toolbar>
    </el-row>

    <el-table v-loading="loading" :data="gatewayList" @selection-change="handleSelectionChange">
      <el-table-column type="selection" width="55" align="center" />
      
      <el-table-column label="在线状态" align="center" width="100">
        <template v-slot="scope">
          <el-tag :type="scope.row.isOnline ? 'success' : 'info'" effect="dark" size="small">
            <i :class="scope.row.isOnline ? 'el-icon-success' : 'el-icon-error'"></i>
            {{ scope.row.isOnline ? '在线' : '离线' }}
          </el-tag>
        </template>
      </el-table-column>

      <el-table-column label="网关设备名称" align="center" prop="gatewayName" min-width="150" show-overflow-tooltip />
      <el-table-column label="所属监测站点" align="center" prop="stationName" min-width="150" show-overflow-tooltip />
      
      
      <el-table-column label="上报周期(单位分)" align="center" prop="gatewayPeriod" min-width="150" show-overflow-tooltip />
      <el-table-column label="采集周期(单位分)" align="center" prop="gatewaySami" min-width="150" show-overflow-tooltip />
      
      <el-table-column label="最后一次上报时间" align="center" prop="lastReportTime" width="160">
        <template v-slot="scope">
          <span>{{ parseTime(scope.row.lastReportTime, '{y}-{m}-{d} {h}:{i}:{s}') }}</span>
        </template>
      </el-table-column>
      <el-table-column label="备注" align="center" prop="remark" min-width="120" show-overflow-tooltip/>
      <el-table-column 
        label="操作" 
        align="center" 
        class-name="small-padding fixed-width" 
        width="340" 
        fixed="right"
      >
        <template v-slot="scope">
          <div class="action-wrap">
            <el-button
              class="action-button"
              size="mini"
              type="text"
              icon="el-icon-view"
              @click="handleView(scope.row)"
              v-hasPermi="['aulibrain:gateway:query']"
            >详情</el-button>

            <el-button
              class="action-button history-button"
              size="mini"
              type="text"
              icon="el-icon-document"
              @click="handleGoToHistory(scope.row)"
              v-hasPermi="['aulibrain:gateway:transparent']"
            >采集历史原始报文</el-button>

            <el-button
              class="action-button"
              size="mini"
              type="text"
              icon="el-icon-edit"
              @click="handleUpdate(scope.row)"
              v-hasPermi="['aulibrain:gateway:edit']"
            >修改</el-button>
            
            <el-button
              class="action-button"
              size="mini"
              type="text"
              icon="el-icon-delete"
              @click="handleDelete(scope.row)"
              v-hasPermi="['aulibrain:gateway:remove']"
            >删除</el-button>
          </div>
        </template>
      </el-table-column>
    </el-table>

    <pagination v-show="total > 0" :total="total" v-model:page="queryParams.pageNum"
      v-model:limit="queryParams.pageSize" @pagination="getList" />

    <el-dialog :title="title" v-model="open" width="700px" append-to-body>
      <el-form ref="form" :model="form" :rules="rules" label-width="150px">

        <el-form-item label="所属监测站点" prop="stationId">
          <el-select v-model="form.stationId" placeholder="请选择所属监测站点" style="width: 100%">
            <el-option v-for="item in stationList" :key="item.stationId" :label="item.stationName"
              :value="item.stationId"></el-option>
          </el-select>
        </el-form-item>
        <el-form-item label="网关设备名称" prop="gatewayName">
          <el-input v-model="form.gatewayName" placeholder="请输入网关设备名称" />
        </el-form-item>
        <el-form-item label="网关设备位置" prop="gatewayLoc">
          <el-input v-model="form.gatewayLoc" placeholder="请输入网关设备位置" />
        </el-form-item>
        

        <el-form-item label="目标服务器地址" required>
          <div style="display: flex; justify-content: space-between; gap: 10px;">
            <el-form-item prop="targetIp" style="margin-bottom: 0; flex: 1;">
              <el-input v-model="form.targetIp" placeholder="IP地址" />
            </el-form-item>

            <span style="font-weight: bold; color: #909399;">:</span>

            <el-form-item prop="targetPort" style="margin-bottom: 0; width: 120px;">
              <el-input v-model="form.targetPort" placeholder="端口" />
            </el-form-item>
          </div>

          <div class="form-tip">
            <i class="el-icon-info"></i> 技术报告仅确认通过 MQTT 接入 OneNET，未给出具体服务器地址与端口
          </div>
        </el-form-item>

        <el-form-item label="上报周期(分)" prop="gatewayPeriod">
          <el-input v-model="form.gatewayPeriod" placeholder="请输入上报周期" />
        </el-form-item>
        <el-form-item label="采集周期(分)" prop="gatewaySami">
          <el-input v-model="form.gatewaySami" placeholder="请输入采集周期" />
        </el-form-item>

        <el-form-item label="上报等待回复(秒)" prop="gatewayRepo">
          <el-input v-model="form.gatewayRepo" placeholder="请输入" />
        </el-form-item>

        <el-form-item label="抄表设置参数" prop="gatewayYblx">
          <el-input v-model="form.gatewayYblx" type="textarea" placeholder="请输入内容" />
        </el-form-item>
        <el-form-item label="抄表命令" prop="gatewayCbml">
          <el-input v-model="form.gatewayCbml" type="textarea" placeholder="请输入内容" />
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

    <el-dialog :title="title" v-model="openView" width="800px" append-to-body>
      <el-descriptions border :column="2" label-width="140px">

        <el-descriptions-item label="网关名称">
          {{ form.gatewayName }}
        </el-descriptions-item>

        <el-descriptions-item label="所属监测站点">
          {{ form.stationName || form.stationId }}
        </el-descriptions-item>

        <el-descriptions-item label="在线状态">
          <el-tag :type="form.isOnline ? 'success' : 'info'" size="small">
            {{ form.isOnline ? '在线' : '离线' }}
          </el-tag>
        </el-descriptions-item>

        

        <el-descriptions-item label="设备位置" :span="2">
          {{ form.gatewayLoc }}
        </el-descriptions-item>

        <el-descriptions-item label="目标服务器">
          {{ form.targetIp }} : {{ form.targetPort }}
        </el-descriptions-item>

        <el-descriptions-item label="上报周期">
          {{ form.gatewayPeriod }} 分
        </el-descriptions-item>

        <el-descriptions-item label="采集周期">
          {{ form.gatewaySami }} 分
        </el-descriptions-item>

        <el-descriptions-item label="等待回复时间">
          {{ form.gatewayRepo }} 秒
        </el-descriptions-item>

        <el-descriptions-item label="最后一次上报时间" :span="2">
          {{ parseTime(form.lastReportTime, '{y}-{m}-{d} {h}:{i}:{s}') }}
        </el-descriptions-item>

        <el-descriptions-item label="抄表参数 (YBLX)" :span="2">
          <div style="word-break: break-all;">{{ form.gatewayYblx }}</div>
        </el-descriptions-item>

        <el-descriptions-item label="抄表命令 (CBML)" :span="2">
          <div style="word-break: break-all;">{{ form.gatewayCbml }}</div>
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
import { listGateway, getGateway, delGateway, addGateway, updateGateway } from "@/api/aulibrain/gateway"
import { listAllStation } from "@/api/aulibrain/station"
import useUserStore from '@/store/modules/user'

export default {
  name: "Gateway",
  data() {
    return {
      loading: true,
      ids: [],
      single: true,
      multiple: true,
      showSearch: true,
      total: 0,
      gatewayList: [],
      stationList: [],
      title: "",
      openView: false,
      open: false,
      queryParams: {
        pageNum: 1,
        pageSize: 10,
        deptId: null,
        stationId: null,
        gatewayName: null,
        gatewayLoc: null,
        gatewayDtu: null,
        gatewayModel: null,
        gatewayIp: null,
        gatewayPort: null,
        targetIp: null,
        targetPort: null,
        gatewayPeriod: null,
        gatewaySami: null,
        gatewayRepo: null,
        gatewayYbclr: null,
        gatewayYblx: null,
        gatewayCbml: null,
        runMode: null,
        runState: null,
        status: null,
        lastReportTime: null,
        gWarning: null,
        gWarninginfo: null,
      },
      form: {
        targetIp: '',
        targetPort: '',
        isOnline: false
      },
      rules: {
        stationId: [
          { required: true, message: "所属监测站点不能为空", trigger: "blur" }
        ],
        gatewayName: [
          { required: true, message: "网关设备名称不能为空", trigger: "blur" }
        ],
        targetIp: [
          { required: true, message: "目标服务器IP地址不能为空", trigger: "blur" }
        ],
        targetPort: [
          { required: true, message: "目标服务器端口号不能为空", trigger: "blur" }
        ],
        gatewayPeriod: [
          { required: true, message: "上报周期不能为空", trigger: "blur" }
        ],
      }
    }
  },
  created() {
    this.getList()
    const userStore = useUserStore()
  },
  methods: {
    
    getList() {
      this.loading = true
      listGateway(this.queryParams).then(response => {
        const rows = response.rows;
        this.calculateStatus(rows);
        this.gatewayList = rows;
        this.total = response.total;
        this.loading = false
      })
    },
    
    
    calculateStatus(list) {
      if (!list || list.length === 0) return;
      
      const now = new Date().getTime();
      const bufferTime = 2 * 60 * 1000;

      list.forEach(item => {
        item.isOnline = false;
        if (item.lastReportTime) {
          const lastTime = new Date(item.lastReportTime).getTime();
          let periodMinutes = item.gatewayPeriod ? parseInt(item.gatewayPeriod) : 5;
          if (isNaN(periodMinutes) || periodMinutes <= 0) periodMinutes = 5;
          
          const periodTime = periodMinutes * 60 * 1000;
          if ((now - lastTime) <= (periodTime + bufferTime)) {
            item.isOnline = true;
          }
        }
      });
    },

    
    refreshStatus() {
      this.getList();
      this.$message.success("状态已同步");
    },

    
    getStationList() {
      this.loading = true
      listAllStation(this.queryParams).then(response => {
        this.stationList = response.rows
        this.loading = false
      })
    },
    cancel() {
      this.open = false
      this.reset()
    },
    reset() {
      this.form = {
        gatewayId: null,
        deptId: null,
        stationId: null,
        gatewayName: null,
        gatewayLoc: null,
        gatewayDtu: null,
        gatewayModel: null,
        gatewayIp: null,
        gatewayPort: null,
        targetIp: '',
        targetPort: '',
        gatewayPeriod: null,
        gatewaySami: null,
        gatewayRepo: null,
        gatewayYbclr: null,
        gatewayYblx: null,
        gatewayCbml: null,
        runMode: null,
        runState: null,
        status: null,
        lastReportTime: null,
        gWarning: null,
        gWarninginfo: null,
        delFlag: null,
        updateBy: null,
        updateTime: null,
        remark: null,
        isOnline: false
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
      this.ids = selection.map(item => item.gatewayId)
      this.single = selection.length !== 1
      this.multiple = !selection.length
    },
    
    handleAdd() {
      this.getStationList()
      this.reset()
      const userStore = useUserStore()
      this.form.deptId = userStore.deptId
      this.open = true
      this.title = "添加网关信息"
    },
    
    handleUpdate(row) {
      this.getStationList()
      this.reset()
      const gatewayId = row.gatewayId || this.ids
      getGateway(gatewayId).then(response => {
        this.form = response.data
        this.open = true
        this.title = "修改网关信息"
      })
    },
    
    submitForm() {
      this.$refs["form"].validate(valid => {
        if (valid) {
          if (this.form.gatewayId != null) {
            updateGateway(this.form).then(response => {
              this.$modal.msgSuccess("修改成功")
              this.open = false
              this.getList()
            })
          } else {
            addGateway(this.form).then(response => {
              this.$modal.msgSuccess("新增成功")
              this.open = false
              this.getList()
            })
          }
        }
      })
    },
    
    handleDelete(row) {
      const gatewayIds = row.gatewayId || this.ids
      const gatewayName = row.gatewayName
      this.$modal.confirm('是否确认删除网关 “' + gatewayName + '” 的数据？').then(function () {
        return delGateway(gatewayIds)
      }).then(() => {
        this.getList()
        this.$modal.msgSuccess("删除成功")
      }).catch(() => { })
    },
    
    handleExport() {
      this.download('aulibrain/gateway/export', {
        ...this.queryParams
      }, `gateway_${new Date().getTime()}.xlsx`)
    },
    
    handleView(row) {
      this.reset();
      const gatewayId = row.gatewayId || this.ids;
      getGateway(gatewayId).then(response => {
        this.form = response.data;
        this.calculateStatus([this.form]);
        this.openView = true;
        this.title = "网关详细信息";
      });
    },
    
    handleGoToHistory(row) {
      this.$router.push({
        name: 'GatewayHistoryMessage',
        query: {
          gatewayId: row.gatewayId,
          gatewayName: row.gatewayName
        }
      })
    },
  }
}
</script>

<style scoped>

.form-tip {
  font-size: 12px;
  color: #909399;
  line-height: 20px;
  margin-top: 4px;
}

.action-wrap {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: center;
  gap: 0 12px;
  line-height: 1.8;
}

.action-button {
  margin-left: 0 !important;
}

.history-button {
  min-width: 108px;
}
</style>
