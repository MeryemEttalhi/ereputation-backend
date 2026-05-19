# ──────────────────────────────────────────────
# Phase 2 — Google OAuth2 authentication
# ──────────────────────────────────────────────
# This service will handle the OAuth2 flow to authenticate
# with the Google Business Profile API.
#
# Steps to implement in Phase 2 :
#   1. Redirect user to Google OAuth2 consent screen
#   2. Receive authorization code via callback
#   3. Exchange code for access_token + refresh_token
#   4. Store tokens securely (encrypted in MongoDB)
#   5. Refresh access_token automatically when expired
#
# Required Google scopes :
#   - https://www.googleapis.com/auth/business.manage
# ──────────────────────────────────────────────

raise NotImplementedError("GoogleAuthService is not implemented yet — Phase 2")
