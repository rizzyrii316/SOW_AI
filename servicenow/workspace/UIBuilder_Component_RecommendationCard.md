# SOW Recommendation Card (UI Builder)

Create a custom component with these props:
- `data` (object): recommendation payload
- `loading` (boolean)
- `error` (string)

## Suggested sections
- Incident Summary
- Similar Historical Incidents (top 5)
- Historical Resolutions
- Recommended Next Steps
- Suggested Resolution Notes
- Suggested Resolution Code
- Confidence + Disclaimer + Feedback thumbs

## Client state flow
1. Watch issue description field value.
2. Debounce 600ms.
3. Call Scripted REST/Ajax endpoint.
4. Render collapsible sections.
5. Add thumbs up/down action that calls `/api/v1/feedback`.

## Keyword highlight logic
Use token overlap between current issue words and each similar ticket issue text.

Pseudo:
```javascript
const tokens = new Set(issue.toLowerCase().split(/\\W+/).filter(Boolean));
function highlight(text) {
  return text.split(/(\\W+)/).map(tok => tokens.has(tok.toLowerCase()) ? `<mark>${tok}</mark>` : tok).join("");
}
```
