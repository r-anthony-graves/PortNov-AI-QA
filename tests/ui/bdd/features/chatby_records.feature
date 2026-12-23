@chatby_portal
Feature: Contacts, dialog export and local times

  Background:
    Given I am signed in to the Portal

  @TEST_AIQO26-731 @TEST_AIQO26-732 @positive
  Scenario: TC-49 Find Contacts in the menu
    Then "Contacts" comes right after "Chat Templates" and before "Calendars" in the menu

  @TEST_AIQO26-731 @TEST_AIQO26-732 @TEST_AIQO26-733 @positive
  Scenario: TC-49 TC-50 TC-51 Make one contact from two chats of the same person and delete it
    Given the test contact does not exist
    And I open the Links tab of an existing chat template
    And I create a chat link "QA BDD contact"
    And a new visitor opens the chat link "QA BDD contact"
    And the visitor enters the chat
    When the visitor types "My name is Taylor Testwell. My phone number is (202) 555-0143." and presses Enter
    And the chat has 2 messages
    Then the contact "Taylor Testwell" appears with "(202) 555-0143"
    And the contact list has the columns "Name, Contacts, Updated, Sessions, Delete"
    When I open the Links tab again
    And a new visitor opens the chat link "QA BDD contact"
    And the visitor enters the chat
    And the visitor types "My phone number is +1 202 555 0143 and my email is taylor.testwell@example.com." and presses Enter
    And the chat has 2 messages
    Then the contact "Taylor Testwell" appears with "taylor.testwell@example.com"
    And there is one contact "Taylor Testwell" with 2 sessions
    When I open the sessions of the contact "Taylor Testwell"
    Then 2 sessions are listed
    When I ask to delete the contact "Taylor Testwell"
    Then I am asked to confirm "Delete this contact? Chat sessions and transcripts will remain available."
    When I close the question with "Cancel"
    Then there is one contact "Taylor Testwell" with 2 sessions
    When I ask to delete the contact "Taylor Testwell"
    And I confirm the change
    Then there is no contact "Taylor Testwell"
    When I open the old address of the contact sessions
    Then the page says "Contact filter is not available."

  @TEST_AIQO26-733 @negative
  Scenario: TC-51 Handle a wrong contact in the address safely
    When I open the chat sessions with "?ContactId=11111111-2222-3333-4444-555555555555"
    Then the page says "Contact filter is not available."
    When I open the chat sessions with "?ContactId=abc"
    Then chat sessions are listed

  @TEST_AIQO26-728 @positive
  Scenario: TC-46 See the dialog export
    Given I open the dialog export
    Then the export has the filters "Chat template, Status, Period, From, To, Search"
    And the export has the columns "Session, Chat template, Status, Started, Last activity, Completed, Messages, Collected data, Attachments"

  @TEST_AIQO26-728 @negative
  Scenario: TC-46 Keep downloads off on the Free plan
    Given I open the dialog export
    Then the export says "Dialog Export is not available on the current plan."
    And the export offers "XLSX, CSV, JSON, PDF" but no download is possible

  @TEST_AIQO26-728 @negative
  Scenario: TC-46 Ask for a smaller export
    Given I open the dialog export
    And more than 100 dialogs match the export filters
    Then the export says "Too many dialogs for direct export. Narrow the filters before downloading."

  @TEST_AIQO26-728 @positive
  Scenario: TC-46 Filter the dialogs and keep the filter after a reload
    Given I open the dialog export
    When I filter the export by "Status" "Abandoned"
    Then every listed dialog has "Abandoned" in the column "Status"
    When I reload the dialog export
    Then the export filter "Status" is "Abandoned"
    And every listed dialog has "Abandoned" in the column "Status"

  @TEST_AIQO26-728 @negative
  Scenario: TC-46 Explain an empty result and wrong dates
    Given I open the dialog export
    When I filter the export by "Search" "zzz-no-such-dialog"
    Then the export says "No dialogs match these filters"
    When I filter the export from "2026-12-20" to "2026-12-10"
    Then the export says "Start date cannot be after end date."
    And the export filter "From" is "2026-12-20"

  @TEST_AIQO26-729 @positive
  Scenario: TC-47 Show times in the American format
    Given I open the dialog export
    Then every time in the export looks like "MM/dd/yyyy h:mm AM (zone)", or "-" when there is none

  # These two time zones have no summer time, so the difference with UTC never changes.
  @TEST_AIQO26-730 @positive
  Scenario Outline: TC-48 Show session times in my own time zone, <zone>
    When I open the chat sessions on a computer in the time zone "<zone>"
    Then the session times are the UTC times <hours> hours shifted

    Examples:
      | zone            | hours |
      | America/Phoenix | -7    |
      | Asia/Tokyo      | 9     |
