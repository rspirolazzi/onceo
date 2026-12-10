FROM node:22-slim AS build
WORKDIR /app
ENV NEXT_TELEMETRY_DISABLED=1
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
# Ver next.config.ts: omite tipos y lint solo en esta imagen
ENV SKIP_BUILD_CHECKS=1
RUN npm run build && npm prune --omit=dev

FROM node:22-slim
WORKDIR /app
ENV NODE_ENV=production NEXT_TELEMETRY_DISABLED=1 SKIP_BUILD_CHECKS=1
COPY --from=build /app ./
USER node
EXPOSE 3000
CMD ["node", "scripts/run-next.mjs", "start"]
