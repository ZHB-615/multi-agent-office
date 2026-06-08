<template>
  <el-card>
    <template #header><span>📝 审批列表</span></template>
    <el-table :data="approvals" stripe>
      <el-table-column prop="employee_name" label="申请人" />
      <el-table-column prop="type" label="类型" />
      <el-table-column prop="date" label="日期" />
      <el-table-column prop="leader_name" label="审批人" />
      <el-table-column prop="status" label="状态">
        <template #default="{ row }">
          <el-tag :type="row.status === 'approved' ? 'success' : row.status === 'rejected' ? 'danger' : 'warning'">
            {{ row.status === 'pending' ? '待审批' : row.status === 'approved' ? '已通过' : '已拒绝' }}
          </el-tag>
        </template>
      </el-table-column>
    </el-table>
  </el-card>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'

const approvals = ref([])

onMounted(async () => {
  const res = await axios.get('/api/approvals')
  approvals.value = res.data
})
</script>