<template>
  <el-card>
    <template #header><span>📋 任务看板</span></template>
    <el-table :data="tasks" stripe>
      <el-table-column prop="title" label="任务" />
      <el-table-column prop="assignee_name" label="负责人" />
      <el-table-column prop="deadline" label="截止日期" />
      <el-table-column prop="status" label="状态">
        <template #default="{ row }">
          <el-tag :type="row.status === 'completed' ? 'success' : 'warning'">
            {{ row.status === 'completed' ? '已完成' : '待处理' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" v-if="false">
        <template #default>
          <el-button size="small" type="success">完成</el-button>
        </template>
      </el-table-column>
    </el-table>
  </el-card>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'

const tasks = ref([])

onMounted(async () => {
  const res = await axios.get('/api/tasks')
  tasks.value = res.data
})
</script>