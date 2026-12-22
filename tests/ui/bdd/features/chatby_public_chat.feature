@chatby_portal
Feature: Public chat page

  # Every sent message uses the monthly message limit (250 on Free), so few messages are sent.
  Background:
    Given I am signed in to the Portal

  @TEST_AIQO26-707 @TEST_AIQO26-698 @positive
  Scenario: TC-19 and TC-28 Read the notice before the chat opens
    Given I open the Links tab of an existing chat template
    And I create a chat link "QA BDD chat"
    When a new visitor opens the chat link "QA BDD chat"
    Then the visitor sees "You are entering AI-assisted chat"
    And the visitor sees "Information will be shared with the link owner and may be processed by service providers."
    And the visitor sees "By entering this chat you also agree to the Terms of service and Privacy Policy"
    And the visitor sees no message box
    When the visitor enters the chat
    Then the visitor can still write a message
    And the chat has 0 messages
    And the chat logo is 50 by 50 pixels

  # Both links open a page that says "This chat link does not exist or is not available."
  @TEST_AIQO26-707 @positive @known_defect
  Scenario Outline: TC-28 Read the <link> without signing in
    Given I open the Links tab of an existing chat template
    And I create a chat link "QA BDD legal"
    When a new visitor opens the chat link "QA BDD legal"
    Then the visitor can read "<link>" at the page "<title>"

    Examples:
      | link             | title   |
      | Terms of service | Terms   |
      | Privacy Policy   | Privacy |

  @TEST_AIQO26-707 @negative
  Scenario: TC-28 Reject a blank message
    Given I open the Links tab of an existing chat template
    And I create a chat link "QA BDD blank"
    And a new visitor opens the chat link "QA BDD blank"
    And the visitor enters the chat
    When the visitor sends only spaces
    Then the visitor is told "Enter a message before sending."
    And the visitor can still write a message
    And the chat has 0 messages

  # The site accepts the message and the assistant answers it.
  @TEST_AIQO26-707 @negative @known_defect
  Scenario: TC-28 Reject a message of 2001 characters
    Given I open the Links tab of an existing chat template
    And I create a chat link "QA BDD long"
    And a new visitor opens the chat link "QA BDD long"
    And the visitor enters the chat
    When the visitor sends a message of 2001 characters
    Then the assistant does not answer

  @TEST_AIQO26-707 @TEST_AIQO26-708 @TEST_AIQO26-703 @TEST_AIQO26-698 @positive
  Scenario: TC-19, TC-24, TC-28 and TC-29 Talk to the assistant and keep the conversation
    Given I note the usage of "Monthly chat messages"
    And I open the Links tab of an existing chat template
    And I create a chat link "QA BDD talk"
    And a new visitor opens the chat link "QA BDD talk"
    And the visitor uses a phone-sized screen
    And the visitor enters the chat
    When the visitor types "Hello <b>QA</b>" and presses Enter
    Then the chat has 2 messages
    And message 1 of the chat contains "You Hello <b>QA</b>"
    And message 2 of the chat contains "Agent"
    And the message box is empty
    And the chat page fits the screen without scrolling
    When the visitor reloads the page
    Then the chat has 2 messages
    And the usage of "Monthly chat messages" went up by 2
    When I watch the session of the chat link "QA BDD talk"
    Then the Portal shows the "Client" message "Hello <b>QA</b>" without reloading

  @TEST_AIQO26-703 @negative
  Scenario: TC-24 Block attachments on the Free plan
    Given I note the usage of "Monthly chat messages"
    And I open the Links tab of an existing chat template
    And I create a chat link "QA BDD attachment"
    And a new visitor opens the chat link "QA BDD attachment"
    And the visitor enters the chat
    When the visitor tries to attach a picture
    Then the visitor is told "Attachments are not available for this chat."
    And the usage of "Monthly chat messages" went up by 0

  @TEST_AIQO26-708 @positive
  Scenario: TC-29 Start with one opening message from the bot
    Given I open an existing chat template
    When I choose "Bot" as the chat initiator
    And I enter "Hello, this is QA intake." as the template "Opening message"
    And I save the chat template
    And I open the Links tab again
    And I create a chat link "QA BDD opening"
    And a new visitor opens the chat link "QA BDD opening"
    And the visitor enters the chat
    Then the chat has 2 messages
    And message 1 of the chat contains "Agent Hello, this is QA intake."
    When the visitor reloads the page
    Then the chat has 2 messages
