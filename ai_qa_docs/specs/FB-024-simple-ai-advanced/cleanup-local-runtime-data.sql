/*
FB-024 local/test cleanup only.

Run only against a disposable development database after confirming the target.
This intentionally clears runtime chat/intake data while preserving templates,
links, users, settings, and schema objects.
*/

DELETE FROM [dbo].[ChatSessionSummaries];
DELETE FROM [dbo].[ChatSessionFieldValues];
DELETE FROM [dbo].[ChatSessionAiRuns];
DELETE FROM [dbo].[ChatMessages];
DELETE FROM [dbo].[ChatSessions];
