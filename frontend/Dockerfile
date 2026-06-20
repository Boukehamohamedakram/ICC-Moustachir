FROM node:18-alpine

WORKDIR /app

# Install dependencies
COPY package.json .
RUN npm install

# Copy source files
COPY index.html .
COPY vite.config.js .
COPY .env .
COPY src/ ./src/

# Expose Vite dev port
EXPOSE 5173

# Run development server
CMD ["npm", "run", "dev"]
