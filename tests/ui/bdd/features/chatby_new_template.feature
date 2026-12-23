@chatby_portal
Feature: New chat templates

  # These scenarios use the last free chat template of the plan, so do not run them in parallel with
  # other tests that create a chat template. Each new template is deleted at the end.
  Background:
    Given I am signed in to the Portal
    And my plan has a free chat template
    And I note my chat templates

  @TEST_AIQO26-792 @TEST_AIQO26-684 @positive
  Scenario: TC-07 and TC-73 Create a chat template that the bot starts
    When I start a new chat template
    Then the new chat template has no "Advanced" tab
    When I fill in all details of the new chat template
    And I save the new chat template
    Then I see the message "Chat template saved."
    And the saved chat template has all details that I entered
    And the chat template "QA BDD intake" is listed with the initiator "Bot"
    And I have one chat template more than before

  # The requirements disagree on whether a chat ends by itself (FIX-005 and FB-027), so that is not checked.
  @TEST_AIQO26-792 @positive
  Scenario: TC-07 Talk to the bot of a new chat template
    When I start a new chat template
    And I fill in all details of the new chat template
    And I save the new chat template
    And I create a chat link "QA BDD intake link"
    And a new visitor opens the chat link "QA BDD intake link"
    And the visitor enters the chat
    Then the chat has 2 messages
    And message 1 of the chat contains "Hello! I am the QA intake assistant. What is your name?"
    When the visitor reloads the page
    Then the chat has 2 messages
    When the visitor types "My name is Taylor." and presses Enter
    Then the chat has 4 messages
    When the visitor types "I need a quote for window cleaning." and presses Enter
    Then the chat has 6 messages
    When I watch the session of the chat link "QA BDD intake link"
    Then the Portal has collected the "Name" "Taylor"
    And the collected fields do not show "missingFields, nextQuestion, isComplete, diagnostics"

  @TEST_AIQO26-684 @negative
  Scenario: TC-73 Start with an empty System Prompt that must be filled in
    When I start a new chat template
    Then the new System Prompt is empty
    When I start the new chat template again
    Then the new System Prompt is empty
    When I name the new chat template "QA BDD empty prompt"
    And I choose "Client" as the initiator of the new chat template
    And I save the new chat template
    Then the new chat template shows the error "The SystemPrompt field is required."
    And my chat templates are unchanged

  @TEST_AIQO26-684 @positive
  Scenario: TC-73 Fill the empty System Prompt from a system template
    When I start a new chat template
    And I choose the system template "General - Contact request" for the new chat template
    And I close the question with "Cancel"
    Then the new System Prompt is empty
    When I choose the system template "General - Contact request" for the new chat template
    And I confirm
    Then the new System Prompt holds the text of the system template
    When I name the new chat template "QA BDD system prompt"
    And I choose "Client" as the initiator of the new chat template
    And I add "QA line at the end" to the new System Prompt
    And I save the new chat template
    Then I see the message "Chat template saved."
    And the System Prompt is unchanged

  @TEST_AIQO26-677 @positive
  Scenario: TC-69 Finish Quick Setup with a ready-made template
    Given I open Quick Setup
    When I choose the ready-made template "General - Contact request"
    And I tell the assistant "QA BDD final link"
    And I confirm the setup
    Then the assistant gives one final message with one link to the chat
    When a new visitor opens the link of the final message
    Then the visitor can enter the chat
    And the chat initiator is "Bot"
    And the template "Opening message" is ""
    And the template "Completion message" is ""

  @TEST_AIQO26-677 @positive
  Scenario: TC-69 Finish Quick Setup with my own description and add messages later
    Given I open Quick Setup
    When I tell the assistant "A bot that starts the chat and collects maintenance requests from tenants"
    And I confirm the setup
    Then the assistant gives one final message with one link to the chat
    And the chat initiator is "Bot"
    And the template "Opening message" is ""
    And the template "Completion message" is ""
    When I enter "QA opening" as the template "Opening message"
    And I enter "QA completion" as the template "Completion message"
    And I save the chat template
    And I open the chat template again
    Then the template "Opening message" is "QA opening"
    And the template "Completion message" is "QA completion"
