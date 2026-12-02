FROM node:22-bookworm-slim AS build
WORKDIR /app
COPY package*.json angular.json tsconfig*.json ./
COPY public ./public
COPY src ./src
RUN npm ci && npm run build && rm -rf node_modules

FROM nginx:1.28-alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist/frontend/browser /usr/share/nginx/html
