
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// for local

export default defineConfig({
  plugins: [react()],
  server: {
    host: '0.0.0.0',
    port: 5173,
    proxy: {
      '/rides': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
      },
      '/food': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
      },
      '/maps': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
      },
    },
  },
})


// for docker 

// export default defineConfig({
//   plugins: [react()],
//   server: {
//     host: '0.0.0.0',
//     port: 5173,
//     proxy: {
//       '/rides': {
//         target: 'http://backend-rido:8000',
//         changeOrigin: true,
//       },
//       '/food': {
//         target: 'http://backend-rido:8000',
//         changeOrigin: true,
//       },
//       '/maps': {
//         target: 'http://backend-rido:8000',
//         changeOrigin: true,
//       },
//     },
//   },
// })



// export default defineConfig({
//   plugins: [react()],
//   server: {
//     host: '0.0.0.0',
//     port: 5173,
//     allowedHosts: [
//   'frontend-rido',
//   'honor-kit-wishlist-robot.trycloudflare.com',
// ],
//     proxy: {
//       '/rides': {
//         target: 'http://backend-rido:8000',
//         changeOrigin: true,
//       },
//       '/food': {
//         target: 'http://backend-rido:8000',
//         changeOrigin: true,
//       },
//       '/maps': {
//         target: 'http://backend-rido:8000',
//         changeOrigin: true,
//       },
//     },
//   },
// })
