# Path: c:/Users/Saravanan/Downloads/PsyNexus/frontend/Dockerfile
# --- Stage 1: Build the React Application ---
FROM node:18-alpine as build

WORKDIR /app

COPY package*.json ./
RUN npm install

COPY . .
# Ensure we map the API correctly if needed
ENV VITE_API_BASE_URL=/api
RUN npm run build

# --- Stage 2: Serve via Nginx ---
FROM nginx:alpine

# Copy compiled dist folder to Nginx's serving directory
COPY --from=build /app/dist /usr/share/nginx/html

# Replace default Nginx configuration with our custom routing configuration
COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
