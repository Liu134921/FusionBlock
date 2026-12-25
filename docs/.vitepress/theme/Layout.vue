<script setup lang="ts">
import DefaultTheme from 'vitepress/theme'
import AppearanceMode from './AppearanceMode.vue'

const { Layout } = DefaultTheme
</script>

<template>
  <Layout>
    <template #nav-bar-content-after>
      <AppearanceMode variant="bar" />
    </template>
    <template #nav-screen-content-after>
      <AppearanceMode variant="screen" />
    </template>
  </Layout>
</template>