# AI Compass frontend image. Build from the REPO ROOT:
#   docker build -f frontend/Dockerfile -t ai-compass-frontend .
# Point the app at a deployed backend with:
#   --build-arg VITE_API_BASE_URL=https://your-backend.example
# (defaults to same-origin /api, proxied by nginx.conf to the compose
# `backend` service). NOT build-tested locally (no Docker CLI here);
# CI builds this image on every push.
FROM node:24-alpine AS build

WORKDIR /app
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./

ARG VITE_API_BASE_URL=
ENV VITE_API_BASE_URL=$VITE_API_BASE_URL
RUN npm run build

FROM nginx:alpine
COPY frontend/nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 80
