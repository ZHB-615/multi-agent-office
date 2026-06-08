<template>
  <el-container style="height: 100vh">
    <el-aside width="200px" style="background: #2b6cb0; color: white">
      <div style="padding: 20px; font-size: 18px; font-weight: 600">🤖 OfficeMate</div>
      <el-menu
        background-color="#2b6cb0"
        text-color="white"
        active-text-color="#ffd04b"
        :default-active="currentRoute"
        router
      >
        <el-menu-item index="/">
          <el-icon><ChatDotRound /></el-icon>
          <span>AI 对话</span>
        </el-menu-item>
        <el-menu-item index="/tasks">
          <el-icon><List /></el-icon>
          <span>任务看板</span>
        </el-menu-item>
        <el-menu-item index="/approvals">
          <el-icon><DocumentChecked /></el-icon>
          <span>审批列表</span>
        </el-menu-item>
        <el-menu-item index="/notices">
          <el-icon><Bell /></el-icon>
          <span>公告中心</span>
        </el-menu-item>
      </el-menu>
    </el-aside>
    <el-main style="background: #f5f7fa; padding: 20px">
      <router-view />
    </el-main>
  </el-container>
</template>

<script setup>
import { useRoute } from 'vue-router'
import { computed } from 'vue'
import { ChatDotRound, List, DocumentChecked, Bell } from '@element-plus/icons-vue'

const route = useRoute()
const currentRoute = computed(() => route.path)
</script>