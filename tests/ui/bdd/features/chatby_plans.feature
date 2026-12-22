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
    When I open the Branding tab
    Then branding is off with the note "Chat branding is not available on the current plan."
