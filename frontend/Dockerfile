
# ============ Stage 1: Builder ============
FROM node:20-alpine AS builder

WORKDIR /app

# Copy package files
COPY package.json ./
RUN npm install --no-audit --no-fund

# Copy frontend source code
COPY . .

# Build production frontend
RUN npm run build

# ============ Stage 2: Runtime (Nginx) ============
FROM nginx:1.27-alpine AS runtime

# Copy built frontend files
COPY --from=builder /app/dist /usr/share/nginx/html

# Use custom Nginx configuration
COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 5173

# Frontend health check (explicit IPv4)
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=2 \
    CMD wget -q --spider http://127.0.0.1:5173/health || exit 1

CMD ["nginx", "-g", "daemon off;"]
