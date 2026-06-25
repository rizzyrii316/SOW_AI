# API Contract

## POST `/api/v1/recommend`
Headers:
- `x-api-key: <key>`
- `Content-Type: application/json`

Request:
```json
{
  "issue_description": "User unable to connect to VPN after password reset",
  "short_description": "VPN issue",
  "category": "Personal Computing",
  "subcategory": "Computer Support",
  "channel": "chat",
  "interaction_sys_id": "..."
}
```

Response:
```json
{
  "incident_summary": "VPN access failure after credential change.",
  "similar_incidents": [
    {
      "number": "INT0001234",
      "short_description": "VPN login failure",
      "issue_description": "User cannot connect via AnyConnect",
      "resolution_notes": "VPN profile reset and token resync performed.",
      "resolution_code": "Connectivity Issue",
      "assigned_to": "Neha Verma",
      "category": "Personal Computing",
      "subcategory": "Computer Support",
      "score": 0.91
    }
  ],
  "historical_resolutions": [
    "VPN profile reset and token resync performed."
  ],
  "recommended_steps": [
    "Validate user credential sync status.",
    "Reissue VPN profile and test connection."
  ],
  "suggested_resolution_notes": "Reset VPN profile and MFA sync; user validated successful access.",
  "suggested_resolution_code": "Connectivity Issue",
  "possible_assignment_group": "CSM_TEAM_GCC_IT_Hub_Support_Guru",
  "confidence_score": 0.88,
  "disclaimer": "AI recommendation. Validate before closure."
}
```

## POST `/api/v1/feedback`
```json
{
  "interaction_sys_id": "....",
  "recommendation_hash": "sha256...",
  "helpful": true,
  "comment": "Resolved on first attempt"
}
```
