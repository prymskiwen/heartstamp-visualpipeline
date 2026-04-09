FROM node:20-alpine

WORKDIR /app

# Copy root package.json for workspace definition
COPY package.json ./

# Copy package.json for web and shared
COPY apps/web/package.json ./apps/web/
COPY packages/shared/package.json ./packages/shared/

# Install dependencies (NPM will link workspaces)
RUN npm install

# Copy all source code for both packages
COPY apps/web ./apps/web
COPY packages/shared ./packages/shared

WORKDIR /app/apps/web

EXPOSE 3000

CMD ["npm", "run", "dev"]
