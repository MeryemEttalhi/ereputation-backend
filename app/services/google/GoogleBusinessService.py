# ──────────────────────────────────────────────
# Phase 2 — Google Business Profile API
# ──────────────────────────────────────────────
# This service will replace MockStoreService and MockReviewService
# by fetching real data from the Google Business Profile API.
#
# Functions to implement in Phase 2 :
#
#   list_locations(access_token)
#     → GET https://mybusinessbusinessinformation.googleapis.com/v1/accounts/{accountId}/locations
#     → Returns list of physical stores linked to the Google account
#     → Maps to StoreModel (google_location_id = location.name)
#
#   list_reviews(access_token, location_id)
#     → GET https://mybusiness.googleapis.com/v4/accounts/{accountId}/locations/{locationId}/reviews
#     → Returns paginated list of Google reviews
#     → Maps to ReviewModel (google_review_id = review.reviewId)
#
#   reply_to_review(access_token, location_id, review_id, reply_text)
#     → PUT .../reviews/{reviewId}/reply
#     → Posts the company reply to a Google review
#
# All functions will use the tokens stored by GoogleAuthService.
# ──────────────────────────────────────────────

raise NotImplementedError("GoogleBusinessService is not implemented yet — Phase 2")
