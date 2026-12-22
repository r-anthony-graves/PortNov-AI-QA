@chatby_portal
Feature: Send a chat link

  # No scenario sends a real email or SMS.
  Background:
    Given I am signed in to the Portal
    And I open the Links tab of an existing chat template
    And I create a chat link "QA BDD window"

  @TEST_AIQO26-704 @positive
  Scenario: TC-25 See a filled-in email preview
    Given I open the Send Link window of the chat link "QA BDD window"
    Then the Send Link window says "Default email invitation"
    And the email preview has no unfilled placeholder

  # The window shows only the last part of the address, such as "/it2W0U95cE".
  @TEST_AIQO26-704 @negative @known_defect
  Scenario: TC-25 Show the full link address in the Send Link window
    Given I open the Send Link window of the chat link "QA BDD window"
    Then the Send Link window shows the full address of the chat link "QA BDD window"

  @TEST_AIQO26-704 @negative @known_defect
  Scenario: TC-25 Show the full link address in the email preview
    Given I open the Send Link window of the chat link "QA BDD window"
    Then the email preview holds the full address of the chat link "QA BDD window"

  @TEST_AIQO26-704 @TEST_AIQO26-703 @negative
  Scenario: TC-24 and TC-25 Explain that SMS is not in the Free plan
    Given I open the Send Link window of the chat link "QA BDD window"
    Then the Send Link window says "SMS is not available for the current plan."

  # A failed send stays in the history of the link, so these two scenarios share one kept link.
  @TEST_AIQO26-704 @TEST_AIQO26-705 @negative
  Scenario: TC-25 and TC-26 Reject an invalid email address
    Given the kept test link exists
    And I note the usage of "Monthly chat-link sends"
    When I open the Links tab again
    And I open the Send Link window of the chat link "QA BDD send"
    And I try to send the link to the invalid address "qa.client@"
    Then the recipient is still "qa.client@"
    And the usage of "Monthly chat-link sends" went up by 0

  # FR-011 of FB-006 lets the owner delete a link. ChatBy answers "Chat link could not be deleted."
  @TEST_AIQO26-704 @negative @known_defect
  Scenario: TC-25 Delete a link after a failed send
    Given the kept test link exists
    When I open the Send Link window of the chat link "QA BDD send"
    And I try to send the link to the invalid address "qa.client@"
    And I open the Links tab again
    And I choose "Delete Link" for the chat link "QA BDD send"
    And I confirm the change
    Then there is no chat link "QA BDD send"

  @TEST_AIQO26-705 @negative
  Scenario: TC-26 Ask for permission every time
    Given I open the Send Link window of the chat link "QA BDD window"
    Then the permission box says "I have permission to contact this recipient" and is not ticked
    And I cannot send the link
    When I enter the recipient "qa.client@example.com"
    Then I cannot send the link
    When I tick the permission box
    Then I can send the link
    When I close the Send Link window
    And I open the Send Link window of the chat link "QA BDD window"
    Then the permission box says "I have permission to contact this recipient" and is not ticked
    And I cannot send the link

  @TEST_AIQO26-705 @positive
  Scenario: TC-26 Scroll a long email preview
    Given I open the Send Link window of the chat link "QA BDD window"
    Then the email preview is at most 250 pixels high and scrolls
    When I use a phone-sized screen
    Then the page fits the screen width

  @TEST_AIQO26-705 @negative
  Scenario: TC-26 Reject a forged send request without permission
    Given I note the usage of "Monthly chat-link sends"
    When I open the Links tab again
    And I open the Send Link window of the chat link "QA BDD window"
    And a forged request sends the link to "qa.client@example.com" without permission
    Then the request is rejected with status 400
    And the answer has the reason "ContactPermissionRequired" and the message "Confirm that you have permission to contact this recipient."
    And the usage of "Monthly chat-link sends" went up by 0
