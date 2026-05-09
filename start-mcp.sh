#!/bin/bash
# Chạy script này trước khi mở Claude Code
# Usage: ./start-mcp.sh

node node_modules/@supercorp/facebook-mcp/dist/index.js \
  --facebookAppId 27965097716424005 \
  --facebookAppSecret 360d41c32c6ca6990b0ad015943aa1ae \
  --facebookRedirectUri http://localhost:8000/callback \
  --transport sse \
  --port 8000
