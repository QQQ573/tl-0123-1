<template>
  <el-container style="min-height: 100vh">
    <el-header style="background: #1d4e89; display: flex; align-items: center; padding: 0 24px">
      <h1 style="color: #fff; font-size: 20px; margin: 0">县招办考生报名管理系统</h1>
      <el-menu
        mode="horizontal"
        :default-active="currentRoute"
        background-color="#1d4e89"
        text-color="#fff"
        active-text-color="#ffd04b"
        style="margin-left: 40px; border-bottom: none"
        router
      >
        <el-menu-item index="/candidates">考生档案</el-menu-item>
        <el-menu-item index="/batches">报名批次</el-menu-item>
      </el-menu>
    </el-header>
    <el-main style="background: #f0f2f5; padding: 20px">
      <router-view />
    </el-main>
  </el-container>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
const route = useRoute()
const currentRoute = computed(() => route.path)
</script>
