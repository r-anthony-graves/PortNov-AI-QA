@chatby_portal
Feature: Quick Setup assistant

  # A second Quick Setup dialog closes the first one, so do not run these scenarios in parallel.
  # No setup is confirmed here: that needs a free chat template and creates real items.
  Background:
    Given I am signed in to the Portal

  @TEST_AIQO26-789 @positive
  Scenario: TC-04 Find Quick Setup in the menu with its first message and templates
    Given I open Quick Setup
    Then "Quick Setup" comes right after "Dashboard" and before "Chat Templates" in the menu
    And the assistant shows only its first message and the ready-made templates
    And every ready-made template is named "Domain - Description"

  @TEST_AIQO26-789 @positive
  Scenario: TC-04 Get a summary to confirm before anything is created
    Given I note my chat templates
    And I open Quick Setup
    When I choose the ready-made template "General - Contact request"
    And I tell the assistant "QA BDD wizard"
    Then the assistant answers "QA BDD wizard"
    And the assistant answers "one active reusable public link with a random identifier, no open limit and no password"
    And I am asked to confirm the setup in the chat
    And my chat templates are unchanged

  @TEST_AIQO26-790 @positive
  Scenario: TC-05 Name a calendar for a chat that books appointments
    Given I note my chat templates
    And I open Quick Setup
    When I choose the ready-made template "General - Schedule consultation"
    And I tell the assistant "QA BDD booking"
    Then the assistant answers "Calendar name"
    When I send the assistant only spaces
    Then the assistant answers "Please enter"
    When I tell the assistant "QA Salon Calendar"
    Then the assistant answers "QA Salon Calendar"
    And I am asked to confirm the setup in the chat
    And my chat templates are unchanged
    When I open the Portal page "/Calendars"
    Then the page does not mention "QA Salon Calendar"

  @TEST_AIQO26-791 @negative
  Scenario: TC-06 Refuse a message with only spaces
    Given I open Quick Setup
    When I send the assistant only spaces
    Then the assistant answers "Please enter a message before sending."
    And my message was not sent
    And I cannot attach a file

  @TEST_AIQO26-791 @positive
  Scenario: TC-06 Start again with an empty dialog after leaving
    Given I note my chat templates
    And I open Quick Setup
    And I tell the assistant "My name is John Smith, phone +1 202 555 0101. I need a chat for feedback after a dental visit."
    Then my message "My name is John Smith, phone +1 202 555 0101. I need a chat for feedback after a dental visit." is shown unchanged
    And my chat templates are unchanged
    When I open Quick Setup
    Then the assistant shows only its first message and the ready-made templates

  @TEST_AIQO26-676 @TEST_AIQO26-678 @negative
  Scenario: TC-68 Ask for a chat title and refuse a wrong one
    Given I note my chat templates
    And I open Quick Setup
    Then every ready-made template is a button with a green outline
    When I choose the ready-made template "General - Contact request"
    Then the assistant answers "What should this chat be called? This title will be shown to clients when they open the link, so choose an informative name."
    When I send the assistant only spaces
    Then the assistant answers "Please enter"
    When I tell the assistant 161 characters
    Then the assistant answers "160"
    When I tell the assistant "QA BDD title"
    Then the assistant answers "QA BDD title"
    And the assistant does not mention "Calendar name"
    And I am asked to confirm the setup in the chat
    And my chat templates are unchanged
