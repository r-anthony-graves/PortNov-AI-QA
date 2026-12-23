@chatby_portal
Feature: Limits and usage

  Background:
    Given I am signed in to the Portal

  @TEST_AIQO26-701 @positive
  Scenario Outline: TC-22 See the Free limit of <name> on the usage page
    When I open the usage page
    Then the usage of "<name>" has a limit of "<limit>"

    Examples:
      | name                      | limit        |
      | Monthly chat messages     | 250 messages |
      | Active chat templates     | 3 count      |
      | Monthly chat-link sends   | 10 sends     |
      | Campaign contacts         | 5 count      |
      | Campaign parallel threads | 1 threads    |

  @TEST_AIQO26-701 @positive
  Scenario: TC-22 Read the usage table without technical names
    When I open the usage page
    Then every usage row has a readable name and a description
    And the usage table has no "Notification" column
    And "Attachments" is "Disabled" on the usage page
    And "SMS sending" is "Disabled" on the usage page

  @TEST_AIQO26-702 @positive
  Scenario: TC-23 A chat link does not count as a chat template
    Given I note the usage of "Active chat templates"
    And I open the Links tab of an existing chat template
    And I create a chat link "QA BDD quota"
    Then the usage of "Active chat templates" went up by 0

  @TEST_AIQO26-709 @negative
  Scenario: TC-30 Keep chat branding off on the Free plan
    Given I open an existing chat template
    When I open the "Branding" tab of the chat template
    Then the "Branding" tab is off with the note "Chat branding is not available on the current plan."

  @TEST_AIQO26-725 @negative
  Scenario: TC-43 Keep event emails off on the Free plan
    Given I open an existing chat template
    When I open the "Events" tab of the chat template
    Then the "Events" tab is off with the note "Email event notifications are not available on the current plan."
    And the "Events" tab lists the events "Chat Started, Chat Completed, Chat Abandoned / Inactivity Timeout, Attachment Uploaded, Operator Attention Needed, Chat Failed"

  @TEST_AIQO26-725 @to_confirm
  Scenario: TC-43 Show event emails as off on the usage page too
    When I open the usage page
    Then "Event email notifications" is "Disabled" on the usage page

  @TEST_AIQO26-727 @negative
  Scenario: TC-45 Keep webhooks off on the Free plan
    Given I open an existing chat template
    When I open the "Webhooks" tab of the chat template
    Then the "Webhooks" tab is off with the note "Event webhooks are not available on the current plan."
    And the "Webhooks" tab lists the events "Chat Started, Chat Completed, Chat Abandoned / Inactivity Timeout, Attachment Uploaded, Operator Attention Needed, Chat Failed"
    And the "Webhooks" tab says "No webhook endpoints configured."
    And the "Webhooks" tab says "X-ChatBy-Signature"
    And the "Webhooks" tab says "No webhook delivery attempts yet."

  @TEST_AIQO26-739 @positive
  Scenario: TC-57 See my plan and choose which limits can warn me
    When I open the usage page
    Then the usage page says "Current plan Free"
    And I can ask for a warning about "Monthly chat messages, Monthly chat-link sends"
    And the usage page says "No active threshold notifications."

  # A correct warning is not saved, because ChatBy would send a real email.
  @TEST_AIQO26-739 @negative
  Scenario: TC-57 Refuse a usage warning with wrong values
    When I open the usage page
    Then a warning at "0" percent is refused
    And a warning at "101" percent is refused
    When I open the usage page
    And I save the usage warnings without choosing a limit
    Then the usage page shows the error "Choose at least one limit."
    When I open the usage page
    Then the usage page says "No active threshold notifications."
