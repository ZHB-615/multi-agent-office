<template>
  <el-card>
    <template #header><span>📢 公告中心</span></template>
    <el-table :data="notices" stripe>
      <el-table-column prop="title" label="标题" />
      <el-table-column prop="target_dept" label="部门" />
      <el-table-column prop="publisher" label="发布者" />
      <el-table-column prop="published_at" label="发布时间" />
    </el-table>
  </el-card>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'

const notices = ref([])

onMounted(async () => {
  const res = await axios.get('/api/notices')
  notices.value = res.data
})
</script>