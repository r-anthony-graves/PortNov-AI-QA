@chatby_portal
Feature: Chat sessions and operator mode

  Background:
    Given I am signed in to the Portal

  @TEST_AIQO26-719 @positive
  Scenario: TC-40 See the session columns
    Given I open the chat sessions
    Then the session list has the columns "Session, Template, Status, Last activity, Fields, Messages, Attachments, Action"

  # FR-002 of FB-010 asks for the start time, but the list shows only the last activity.
  @TEST_AIQO26-719 @negative @known_defect
  Scenario: TC-40 See when each session started
    Given I open the chat sessions
    Then the session list has the columns "Started"

  @TEST_AIQO26-719 @TEST_AIQO26-716 @TEST_AIQO26-718 @positive
  Scenario Outline: TC-37, TC-39 and TC-40 Filter the sessions by <status>
    Given I open the chat sessions
    When I filter the sessions by status "<status>"
    Then only "<status>" sessions are listed
    When I reload the chat sessions
    Then only "<status>" sessions are listed

    Examples:
      | status          |
      | Active          |
      | Completed       |
      | Blocked         |
      | Abandoned       |
      | Needs attention |

  @TEST_AIQO26-719 @negative
  Scenario: TC-40 See a clear message when no session matches
    Given I open the chat sessions
    When I filter the sessions from a date in the future
    Then the session list says "No sessions match these filters"
    And the session list says "Clear filters"

  @TEST_AIQO26-719 @positive
  Scenario: TC-40 Turn the pages of the session list
    Given there is more than one page of sessions
    Then the sessions from number 1 are shown
    When I go to the "Next" page of sessions
    Then the sessions from number 26 are shown
    When I go to the "Previous" page of sessions
    Then the sessions from number 1 are shown

  @TEST_AIQO26-718 @negative
  Scenario: TC-39 A blocked session can be read but not changed
    Given I open the "Blocked" session list and its newest session
    Then no message can be edited or deleted
    And I cannot write as the operator
    And I cannot pause or resume the bot

  @TEST_AIQO26-716 @negative
  Scenario: TC-37 An abandoned session can be read but not changed
    Given I open the "Abandoned" session list and its newest session
    Then no message can be edited or deleted
    And I cannot write as the operator
    And I cannot pause or resume the bot

  @TEST_AIQO26-717 @TEST_AIQO26-715 @positive
  Scenario: TC-38 Pause the bot, write as the operator and resume
    Given I open the Links tab of an existing chat template
    And I create a chat link "QA BDD operator"
    And a new visitor opens the chat link "QA BDD operator"
    And the visitor enters the chat
    When I watch the session of the chat link "QA BDD operator"
    Then I cannot write as the operator
    And the attachments block says "No attachments available."
    When I pause the bot
    Then I can write as the operator
    When the visitor types "While paused" and presses Enter
    Then the Portal shows the "Client" message "While paused" without reloading
    When I write "Operator line 1" as the operator
    Then the Portal shows the "Operator" message "Operator line 1" without reloading
    When the visitor reloads the page
    Then the chat has 2 messages
    And message 2 of the chat contains "Operator line 1"
    When I write only spaces as the operator
    Then the transcript did not grow
    And no message can be edited or deleted
    When I resume the bot
    And the visitor types "After resume" and presses Enter
    Then the chat has 4 messages
    And message 4 of the chat contains "Agent"
    And I cannot write as the operator

  # The list is connected for live updates, but the session appears only after a reload.
  @TEST_AIQO26-717 @negative @known_defect
  Scenario: TC-38 See a new session in the list without reloading
    Given I open the Links tab of an existing chat template
    And I create a chat link "QA BDD live list"
    And a new visitor opens the chat link "QA BDD live list"
    And I watch the chat session list
    When the visitor enters the chat
    Then the session of the chat link "QA BDD live list" appears without reloading

  # The live connection of the chat page fails, so the message is shown only after a reload.
  @TEST_AIQO26-717 @negative @known_defect
  Scenario: TC-38 Show an operator message to the visitor without reloading
    Given I open the Links tab of an existing chat template
    And I create a chat link "QA BDD live chat"
    And a new visitor opens the chat link "QA BDD live chat"
    And the visitor enters the chat
    And I watch the session of the chat link "QA BDD live chat"
    And I pause the bot
    When I write "Operator line 1" as the operator
    Then the visitor is told "Operator line 1"
