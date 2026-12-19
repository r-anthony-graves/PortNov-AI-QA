# Research: Email confirmation drops when creating UserProfile

## Decision: make `dbo.UserProfile.Id` an auto-generated key in the Database project

**Rationale**: The current runtime path creates a `new UserProfile { UserId = user.Id }` without an explicit `Id`. EF Core Integer Key ConventionThe normal scenario is if the SQL Server column generates a value. The current `Database/dbo/Tables/UserProfile.sql` specifies `[Id] INT NOT NULL PRIMARY KEY` without `IDENTITY`.MS SQL expects a clear value and returns `Cannot insert the value NULL into column 'Id'`.

**Alternatives considered**:

- Generate `Id` in C# before inserting. Rejected: This transfers the database key allocation to the application code, creates race conditions, and contradicts the usual SQL Server identity pattern.
- Use `UserId` as the primary key. Rejected for bugfix: This is a broader schema/model redesign and riskier for existing profiles.
- Leave the Database project unchanged and change only EF mapping. Rejected: source of truth for the schema is `Database`, and the current error is in the SQL schema/runtime agreement.

## Decision: explicitly fix EF mapping for `UserProfile`

**Rationale**: `ApplicationDbContext` is now declaring `DbSet<UserProfile>` and `UserProfile` has `[Table("UserProfile")]`, but key/value generation behavior remainsconventions. For schema-sensitive bugfix, it is better to explicitly describe `ToTable`, `HasKey`, `ValueGeneratedOnAdd`, required `UserId` and max.lengths so that the EF model is readable and verifiable alongside other mappings.

**Alternatives considered**:

- Leave conventions. Rejected: The bug arose from an implicit discrepancy, and the explicit configuration reduces the risk of recurrence.
- Add EF migration. Rejected by the Constitution: schema changes are implemented through the `Database` project and schema compare/sync.

## Decision: Keep idempotency `CreateUserProfileAsync`

**Rationale**: Confirmation link can be re-opened. The existing `AnyAsync(p => p.UserId == user.Id)` validation must be maintained and the test must confirm that the profile and role are created once.

**Alternatives considered**:

- Always try to insert a profile and catch unique/primary key conflicts. Rejected: This degrades the user script and makes a normal repeat link a noisy bug.

## Decision: Log profile bootstrap failure without token/secrets

**Rationale**: the user should not see the Developer Exception Page, and the developer should quickly see thatconfirmation is successful, but the profile/role bootstrap is not completed. The log must contain correlation/user id, but not confirmation.Token, password, SMTP secrets or connection string.

**Alternatives considered**:

- Drop an exception like this. Rejected: This violates the constitution for predictable error handling.
- To swallow the mistake completely. Rejected: Silent crashes are prohibited and the account may remain incomplete.

## Decision: Verify SQL Server-specific behavior through Database project and manual/SSDT checks

**Rationale**: EF InMemory tests are already useful for business branching, but do not reproduce SQL Server ZZXPH0ZZ/NULL insertbehavior. You need a separate check of table definition and schema compare/sync with the target MS SQL base.

**Alternatives considered**:

- Only rely on InMemory xUnit. Rejected: This will not catch the original class of defect.
- Raise SQL Server in the automatic test for this bugfix. Delayed: no testcontainer/SQL integration in the current projectDatabase project check + manual target DB verification.
