FROM node:24-bookworm-slim
WORKDIR /app
COPY --chown=node:node server.mjs views.mjs service-catalog.mjs site.js interface.js chooser.js theme.js attribution.js scroll-trigger.js gsap.js folio.js main.css pages.css service-page.css ./
COPY --chown=node:node *.html sitemap.xml ./
COPY --chown=node:node media ./media
COPY --chown=node:node scripts/backup-leads.mjs ./scripts/backup-leads.mjs
RUN install -d -m 0700 -o node -g node /app/data
USER node
ENV NODE_ENV=production HOST=0.0.0.0 PORT=3000 LEADS_DB=/app/data/leads.sqlite
EXPOSE 3000
CMD ["node", "server.mjs"]
