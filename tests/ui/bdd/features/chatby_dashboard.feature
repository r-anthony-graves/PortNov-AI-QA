@chatby_portal
Feature: Dashboard

  Background:
    Given I am signed in to the Portal

  @TEST_AIQO26-720 @positive
  Scenario: TC-41 See the four cards for the last 30 days
    Given I open the dashboard
    Then the dashboard period is "30 days"
    And the dashboard cards are "Completion rate, Abandoned sessions, Active chats, Average time"
    And the dashboard does not show "Median time"
    And the abandoned percentage matches its session counts

  @TEST_AIQO26-720 @positive
  Scenario Outline: TC-41 Show the last <days> days
    Given I open the dashboard
    When I choose the dashboard period "<days> days"
    Then the dashboard covers <days> days
    When I reload the dashboard
    Then the dashboard period is "<days> days"
    And the dashboard covers <days> days

    Examples:
      | days |
      | 7    |
      | 30   |
      | 90   |

  @TEST_AIQO26-720 @negative
  Scenario: TC-41 Reject a start date after the end date
    Given I open the dashboard
    When I choose a start date after the end date
    Then the dashboard says "Start date cannot be after end date."
    And the dashboard says "No sessions started in this period"

  @TEST_AIQO26-720 @negative
  Scenario: TC-41 Use 30 days for an unknown period
    When I open the dashboard with "?Period=abc"
    Then the dashboard period is "30 days"
