# Contract: ChatWebApp Foundation

## Purpose

Set a minimum FB-001 external contract for `ChatWebApp`, Docker support and Database schema boundary. This contract does not describe future chat UI, AI behavior, or business APIs.

## Web Surface

| Route | Method | Audience | Expected Result |
|-------|--------|----------|-----------------|
| `/` | GET | Developer/verifier | Minimum start page or health-like response, clearly showing that chat business features are yet to be implemented |

**Rules**:
- The route does not require the end customer to register with FB-001.
- The page should not mimic a full chat UI.
- Critical configuration errors should be diagnosed in logs without revealing secrets.

## Docker Surface

| Artifact | Requirement |
|----------|-------------|
| `ChatWebApp/Dockerfile` | Collects and runs `ChatWebApp` as.NET 8 web app |
| Image runtime | Does not require services other than future general MS SQL dependency |
| Secrets | Does not contain hardcoded connection strings, tokens or passwords |

## Database Schema Contract

| Area | SQL Schema | Rule |
|------|------------|------|
| `Portal` | `dbo` | Existing Identity/UserProfile facilities remain in `dbo` |
| `ChatWebApp` | `chat` | New `ChatWebApp` objects are being created at `chat` |

**Rules**:
- The `chat` is created through the `Database` project.
- FB-001 does not create business chat tables.
- EF migrations are prohibited.
