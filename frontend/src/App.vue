<template>
  <div id="app">
    <router-view />
  </div>
</template>

<script setup>
</script>

<style>
:root {
  --brand-primary: #667eea;
  --brand-accent: #764ba2;
  --content-max-width: 1200px;
  --page-background: #f5f7fa;
  --card-radius: 16px;
  --transition-base: 0.25s ease;
}

* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

html,
body,
#app {
  min-height: 100%;
}

body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', 'Oxygen',
    'Ubuntu', 'Cantarell', 'Fira Sans', 'Droid Sans', 'Helvetica Neue',
    sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  background-color: var(--page-background);
  color: #1f2933;
  line-height: 1.5;
}

a {
  color: inherit;
}

#app {
  display: flex;
  flex-direction: column;
  min-height: 100vh;
}

.el-message {
  left: auto !important;
  right: 24px;
  top: 80px !important;
  transform: none !important;
  margin-top: 12px;
}

@media (max-width: 768px) {
  .el-message {
    right: 16px;
    top: 96px !important;
  }
}

:global(.el-message) {
  left: auto !important;
  right: 24px;
  transform: none !important;
  top: 24px;
}

:global(.el-message.is-center) {
  justify-content: flex-start;
}

@media (max-width: 768px) {
  body {
    font-size: 15px;
  }

  :global(.el-message) {
    right: 16px;
    top: 16px;
  }
}

@media (min-width: 1920px) {
  body {
    font-size: 18px;
  }
}
</style>

