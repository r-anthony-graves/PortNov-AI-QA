# Contract: Simple Session Collected Data UI

## Portal Sessions List

Each row has field progress:

| State | Display |
|-------|---------|
| Simple business JSON parseable and visible fields exist, missing fields known | `<collected> / <collected + missing>` |
| Simple business JSON parseable and visible fields exist, missing fields unknown | collected count may be shown only if existing implementation can do so without implying total; otherwise `Unknown` |
| No structured state | `Unknown` |
| Structured state pending | `Unknown` |
| Structured state failed | `Unknown` |
| Business JSON unparseable or empty | `Unknown` |

`data-fb027-field-progress` should remain `false` when the label is `Unknown`.

## Portal Session Detail

The `Collected fields` panel remains visible.

| State | Display |
|-------|---------|
| Simple business JSON parseable and visible fields exist | one row per business field |
| No structured state | `Unknown` |
| Pending/failed structured state | `Unknown` |
| Business JSON unparseable or empty | `Unknown` |

The panel must not display:

- `missingFields`
- `nextQuestion`
- `isComplete`
- diagnostics
- provider error details
- raw internal JSON envelope
- legacy advanced fields

## Realtime Row Updates

Realtime payloads keep:

- `collectedFieldsProgressKnown`
- `collectedFieldsProgressLabel`

For unknown state:

```json
{
  "collectedFieldsProgressKnown": false,
  "collectedFieldsProgressLabel": "Unknown"
}
```

## Verification

- Post-change UI tests must cover list/detail `Unknown`.
- Existing FB-028 regression must continue to cover business JSON display and metadata hiding.
