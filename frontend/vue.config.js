const { defineConfig } = require('@vue/cli-service')

module.exports = defineConfig({
  transpileDependencies: true,
  devServer: {
    port: 80,  // 如果80端口被占用，Vue会自动使用下一个可用端口（如81）
    proxy: {
      '/api': {
        target: 'http://localhost:5000',
        changeOrigin: true,
        pathRewrite: {
          '^/api': '/api'  // 确保路径正确转发
        }
      }
    }
  }
})

