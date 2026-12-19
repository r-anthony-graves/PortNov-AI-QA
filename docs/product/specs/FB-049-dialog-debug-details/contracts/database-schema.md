# Contract: Database Schema

## New facility

`Database/dbo/Tables/ChatSessionDebugLogEntries.sql`

## Proposed SQL Scheme

```sql
CREATE TABLE [dbo].[ChatSessionDebugLogEntries]
(
    [Id] UNIQUEIDENTIFIER NOT NULL CONSTRAINT [DF_ChatSessionDebugLogEntries_Id] DEFAULT (newid()),
    [ChatSessionId] UNIQUEIDENTIFIER NOT NULL,
    [AiRunId] UNIQUEIDENTIFIER NULL,
    [RelatedMessageId] UNIQUEIDENTIFIER NULL,
    [SequenceNumber] INT NOT NULL,
    [CreatedUtc] DATETIME2(7) NOT NULL,
    [Category] NVARCHAR(40) NOT NULL,
    [Component] NVARCHAR(120) NOT NULL,
    [Stage] NVARCHAR(80) NULL,
    [Severity] NVARCHAR(20) NOT NULL,
    [Role] NVARCHAR(40) NULL,
    [Title] NVARCHAR(160) NOT NULL,
    [Summary] NVARCHAR(1000) NULL,
    [ContentText] NVARCHAR(MAX) NULL,
    [RawProviderOutput] NVARCHAR(MAX) NULL,
    [DetailsJson] NVARCHAR(MAX) NULL,
    [ErrorCode] NVARCHAR(120) NULL,
    [ErrorMessageSafe] NVARCHAR(500) NULL,
    CONSTRAINT [PK_ChatSessionDebugLogEntries] PRIMARY KEY CLUSTERED ([Id] ASC),
    CONSTRAINT [FK_ChatSessionDebugLogEntries_ChatSessions_ChatSessionId]
        FOREIGN KEY ([ChatSessionId]) REFERENCES [dbo].[ChatSessions] ([Id]) ON DELETE CASCADE,
    CONSTRAINT [FK_ChatSessionDebugLogEntries_ChatSessionAiRuns_AiRunId]
        FOREIGN KEY ([AiRunId]) REFERENCES [dbo].[ChatSessionAiRuns] ([Id]),
    CONSTRAINT [FK_ChatSessionDebugLogEntries_ChatMessages_RelatedMessageId]
        FOREIGN KEY ([RelatedMessageId]) REFERENCES [dbo].[ChatMessages] ([Id]),
    CONSTRAINT [CK_ChatSessionDebugLogEntries_SequenceNumber_Positive]
        CHECK ([SequenceNumber] > 0),
    CONSTRAINT [CK_ChatSessionDebugLogEntries_Severity]
        CHECK ([Severity] IN (N'Debug', N'Info', N'Warning', N'Error')),
    CONSTRAINT [CK_ChatSessionDebugLogEntries_Category]
        CHECK ([Category] IN (
            N'ConversationMessage',
            N'LlmRequest',
            N'LlmResponse',
            N'StructuredExtraction',
            N'AppointmentDraft',
            N'CalendarDecision',
            N'DeterministicDecision',
            N'Error'
        ))
);
GO

CREATE UNIQUE INDEX [IX_ChatSessionDebugLogEntries_ChatSession_Sequence]
    ON [dbo].[ChatSessionDebugLogEntries] ([ChatSessionId], [SequenceNumber]);
GO

CREATE INDEX [IX_ChatSessionDebugLogEntries_ChatSession_Created]
    ON [dbo].[ChatSessionDebugLogEntries] ([ChatSessionId], [CreatedUtc], [Id]);
GO

CREATE INDEX [IX_ChatSessionDebugLogEntries_AiRunId]
    ON [dbo].[ChatSessionDebugLogEntries] ([AiRunId])
    WHERE [AiRunId] IS NOT NULL;
GO

CREATE INDEX [IX_ChatSessionDebugLogEntries_RelatedMessageId]
    ON [dbo].[ChatSessionDebugLogEntries] ([RelatedMessageId])
    WHERE [RelatedMessageId] IS NOT NULL;
GO
```

## Database project requirements

- Add a table file to `Database/Database.sqlproj`.
- Do not add EF migrations.
- Check the schema compare/sync plan before applying to a remote target database.
- Ensure that the sync plan only adds a new table, constraints and indexes, without deleting or modifying existing data.
- EF Core mapping in `ApplicationDbContext` must conform to SQL constraints/indexes.

## Retention

`ChatSessionDebugLogEntries` lives as long as `ChatSessions`. `ChatSessions` must remove entries via cascade FK.

Optional FK on `ChatSessionAiRuns` and `ChatMessages` should not have cascade delete to avoid SQL Server multiple cascade paths. The main lifecycle is `ChatSessionId`.

## Backfill

Backfill does not require existing dialogues. Debug log only appears for new processing events after the implementation of FB-049.
