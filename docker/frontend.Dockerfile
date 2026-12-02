# 前端：node 构建 SPA → nginx 托管（/api 反代到 backend，单端口对外）
FROM node:20-alpine AS build
WORKDIR /app
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ .
# VITE_SITE_NAME 等构建期变量：--build-arg VITE_SITE_NAME="我的博客"（写进 .env.local 再构建，确保生效）
ARG VITE_SITE_NAME=
RUN if [ -n "$VITE_SITE_NAME" ]; then echo "VITE_SITE_NAME=$VITE_SITE_NAME" > .env.local; fi && npm run build

FROM nginx:1.27-alpine
COPY docker/nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html
