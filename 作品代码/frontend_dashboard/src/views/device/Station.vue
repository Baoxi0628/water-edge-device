<template>
  <div class="app-container">
    <el-form :model="queryParams" ref="queryForm" size="small" :inline="true" v-show="showSearch" label-width="85px">
      <el-form-item label="监测站点名称" prop="stationName">
        <el-input v-model="queryParams.stationName" placeholder="请输入监测站点名称" clearable @keyup.enter.native="handleQuery"/>
      </el-form-item>
      <el-form-item>
        <el-button type="primary" icon="el-icon-search" size="mini" @click="handleQuery">搜索</el-button>
        <el-button icon="el-icon-refresh" size="mini" @click="resetQuery">重置</el-button>
      </el-form-item>
    </el-form>

    <el-row :gutter="10" class="mb8">
      <el-col :span="1.5">
        <el-button type="primary" plain icon="el-icon-plus" size="mini" @click="handleAdd"
          v-hasPermi="['aulibrain:station:add']">新增</el-button>
      </el-col>
      <el-col :span="1.5">
        <el-button type="success" plain icon="el-icon-edit" size="mini" :disabled="single" @click="handleUpdate"
          v-hasPermi="['aulibrain:station:edit']">修改</el-button>
      </el-col>
      <el-col :span="1.5">
        <el-button type="danger" plain icon="el-icon-delete" size="mini" :disabled="multiple" @click="handleDelete"
          v-hasPermi="['aulibrain:station:remove']">删除</el-button>
      </el-col>
      <el-col :span="1.5">
        <el-button type="warning" plain icon="el-icon-download" size="mini" @click="handleExport"
          v-hasPermi="['aulibrain:station:export']">导出</el-button>
      </el-col>
      <right-toolbar v-model:showSearch="showSearch" @queryTable="getList"></right-toolbar>
    </el-row>

    <el-table v-loading="loading" :data="stationList" @selection-change="handleSelectionChange">
      <el-table-column type="selection" width="55" align="center" />
      
      <el-table-column label="监测站点名称" align="center" prop="stationName" min-width="150" show-overflow-tooltip />
      <el-table-column label="监测站点位置" align="center" prop="stationLoc" min-width="180" show-overflow-tooltip />
      
      <el-table-column label="经度坐标" align="center" prop="sLongitude" min-width="120" show-overflow-tooltip />
      <el-table-column label="纬度坐标" align="center" prop="sLatitude" min-width="120" show-overflow-tooltip />
      <el-table-column label="高程坐标" align="center" prop="sAltitude" min-width="120" show-overflow-tooltip />
      
      <el-table-column label="备注" align="center" prop="remark" min-width="120" show-overflow-tooltip />
      
      <el-table-column label="操作" align="center" class-name="small-padding fixed-width" width="190">
        <template v-slot="scope">
          <el-button
            size="mini"
            type="text"
            icon="el-icon-view"
            @click="handleView(scope.row)"
            v-hasPermi="['aulibrain:station:query']"
          >详情</el-button>

          <el-button
            size="mini"
            type="text"
            icon="el-icon-edit"
            @click="handleUpdate(scope.row)"
            v-hasPermi="['aulibrain:station:edit']"
            style="margin-left: 0px;"
          >修改</el-button>

          <el-button
            size="mini"
            type="text"
            icon="el-icon-delete"
            @click="handleDelete(scope.row)"
            v-hasPermi="['aulibrain:station:remove']"
            style="margin-left: 0px;"
          >删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <pagination v-show="total > 0" :total="total" v-model:page="queryParams.pageNum"
      v-model:limit="queryParams.pageSize" @pagination="getList" />

    <el-dialog :title="title" v-model="open" width="600px" append-to-body>
      <el-form ref="form" :model="form" :rules="rules" label-width="146px">
        <el-form-item label="监测站点名称" prop="stationName">
          <el-input v-model="form.stationName" placeholder="请输入监测站点名称" />
        </el-form-item>
        <el-form-item label="监测站点位置" prop="stationLoc">
          <el-input v-model="form.stationLoc" placeholder="请输入监测站点位置" />
        </el-form-item>
        <el-form-item label="监测站点经度坐标" prop="sLongitude">
          <el-input v-model="form.sLongitude" placeholder="请输入监测站点经度坐标" />
        </el-form-item>
        <el-form-item label="监测站点纬度坐标" prop="sLatitude">
          <el-input v-model="form.sLatitude" placeholder="请输入监测站点纬度坐标" />
          <div style="color: #909399; font-size: 12px; line-height: 1.5; margin-top: 4px;">
            只有填写经纬度后才可以在数据大屏的地图中看到点位标记
          </div>
        </el-form-item>
        <el-form-item label="监测站点高程坐标" prop="sAltitude">
          <el-input v-model="form.sAltitude" placeholder="请输入监测站点高程坐标" />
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

    <el-dialog title="监测站点详细信息" v-model="openView" width="700px" append-to-body>
      <el-descriptions border :column="2" label-width="120px">
        <el-descriptions-item label="站点名称">
          {{ form.stationName }}
        </el-descriptions-item>
        
        

        <el-descriptions-item label="站点位置" :span="2">
          {{ form.stationLoc }}
        </el-descriptions-item>

        <el-descriptions-item label="经度坐标">
          {{ form.sLongitude }}
        </el-descriptions-item>

        <el-descriptions-item label="纬度坐标">
          {{ form.sLatitude }}
        </el-descriptions-item>

        <el-descriptions-item label="高程坐标">
          {{ form.sAltitude }}
        </el-descriptions-item>

        <el-descriptions-item label="创建时间">
          {{ form.createTime }}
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
import { listStation, getStation, delStation, addStation, updateStation } from "@/api/aulibrain/station"
import useUserStore from '@/store/modules/user'

export default {
  name: "Station",
  data() {
    return {
      loading: true,
      ids: [],
      single: true,
      multiple: true,
      showSearch: true,
      total: 0,
      stationList: [],
      title: "",
      open: false,
      openView: false,
      queryParams: {
        pageNum: 1,
        pageSize: 10,
        deptId: null,
        stationName: null,
        stationLoc: null,
        sLongitude: null,
        sLatitude: null,
        sAltitude: null,
        status: null,
      },
      form: {},
      rules: {
        deptId: [
          { required: true, message: "归属部门不能为空", trigger: "change" }
        ],
        stationName: [
          { required: true, message: "监测站点名称不能为空", trigger: "blur" }
        ],
        stationLoc: [
          { required: true, message: "监测站点位置不能为空", trigger: "blur" }
        ],
      },
      enabledDeptOptions: [],
      deptOptions: []
    }
  },
  created() {
    this.getList()
    const userStore = useUserStore()
  },
  methods: {
    
    getList() {
      this.loading = true
      listStation(this.queryParams).then(response => {
        this.stationList = response.rows
        this.total = response.total
        this.loading = false
      })
    },
    cancel() {
      this.open = false
      this.reset()
    },
    reset() {
      this.form = {
        stationId: null,
        deptId: null,
        stationName: null,
        stationLoc: null,
        sLongitude: null,
        sLatitude: null,
        sAltitude: null,
        status: null,
        delFlag: null,
        createBy: null,
        createTime: null,
        updateBy: null,
        updateTime: null,
        remark: null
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
      this.ids = selection.map(item => item.stationId)
      this.single = selection.length !== 1
      this.multiple = !selection.length
    },
    
    handleAdd() {
      this.reset()
      const userStore = useUserStore()
      this.form.deptId = userStore.deptId
      this.open = true
      this.title = "添加监测站点"
    },
    
    handleUpdate(row) {
      this.reset()
      const stationId = row.stationId || this.ids
      getStation(stationId).then(response => {
        this.form = response.data
        this.open = true
        this.title = "修改监测站点信息"
      })
    },
    
    handleView(row) {
      this.reset()
      const stationId = row.stationId || this.ids
      getStation(stationId).then(response => {
        this.form = response.data
        this.openView = true
      })
    },
    
    submitForm() {
      this.$refs["form"].validate(valid => {
        if (valid) {
          if (this.form.stationId != null) {
            updateStation(this.form).then(response => {
              this.$modal.msgSuccess("修改成功")
              this.open = false
              this.getList()
            })
          } else {
            addStation(this.form).then(response => {
              this.$modal.msgSuccess("新增成功")
              this.open = false
              this.getList()
            })
          }
        }
      })
    },
    
    handleDelete(row) {
      const stationIds = row.stationId || this.ids
      const stationName = row.stationName
      this.$modal.confirm('是否确认删除监测站点 “' + stationName + '” 的数据？').then(function () {
        return delStation(stationIds)
      }).then(() => {
        this.getList()
        this.$modal.msgSuccess("删除成功")
      }).catch(() => { })
    },
    
    handleExport() {
      this.download('aulibrain/station/export', {
        ...this.queryParams
      }, `station_${new Date().getTime()}.xlsx`)
    },
  }
}
</script>