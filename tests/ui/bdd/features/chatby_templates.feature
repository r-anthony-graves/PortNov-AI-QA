@chatby_portal
Feature: Chat templates

  Background:
    Given I am signed in to the Portal

  @TEST_AIQO26-793 @negative
  Scenario: TC-08 Block a new chat template when the plan limit is reached
    Given all chat templates of my plan are in use
    Then I cannot start a new chat template
    And the page says "3 / 3"
    And the page says "Remaining: 0"
    When I open the Portal page "/Chats/Create"
    Then the page says "Archive a template or change plan to create another one."
    When I open the Portal page "/Usage"
    Then the page says "Exhausted 3 count 3 count 0 count"

  @TEST_AIQO26-793 @positive
  Scenario: TC-08 Let the client start the chat without an opening message
    Given I open an existing chat template
    When I enter "QA Intake Client 01" as the template "Title"
    And I choose "Client" as the chat initiator
    And I enter "" as the template "Opening message"
    And I enter "Thank you, we will contact you soon." as the template "Completion message"
    And I enter the System Prompt "### Dialog instructions ### Ask for the name."
    And I save the chat template
    And I open the chat template again
    Then the template "Title" is "QA Intake Client 01"
    And the chat initiator is "Client"
    And the template "Opening message" is ""
    And the template "Completion message" is "Thank you, we will contact you soon."
    And the System Prompt is "### Dialog instructions ### Ask for the name."

  @TEST_AIQO26-793 @positive
  Scenario: TC-08 Keep the chat template when I cancel deleting it
    Given I note my chat templates
    And I open an existing chat template
    When I ask to delete the chat template
    Then I am asked to confirm "Delete this chat template?"
    When I close the question with "Cancel"
    Then my chat templates are unchanged

  @TEST_AIQO26-794 @negative
  Scenario Outline: TC-09 Reject a chat template with <problem>
    Given I note my chat templates
    And I open an existing chat template
    When I enter "<title>" as the template "Title"
    And I enter the System Prompt "<prompt>"
    And I save the chat template
    Then the template editor shows the error "<message>"
    And my chat templates are unchanged

    Examples:
      | problem              | title          | prompt     | message                             |
      | an empty title       |                | QA prompt  | The Title field is required.        |
      | an empty prompt      | QA Negative 01 |            | The SystemPrompt field is required. |

  @TEST_AIQO26-794 @negative
  Scenario: TC-09 Reject a title with only spaces
    Given I note my chat templates
    And I open an existing chat template
    When I enter "   " as the template "Title"
    And I save the chat template
    Then the template editor shows the error "The Title field is required."
    And my chat templates are unchanged

  @TEST_AIQO26-794 @negative
  Scenario: TC-09 Reject a title of 161 characters
    Given I note my chat templates
    And I open an existing chat template
    When I enter a template title of 161 characters
    And I save the chat template
    Then the template title has 161 characters
    And my chat templates are unchanged

  @TEST_AIQO26-794 @positive
  Scenario: TC-09 Accept a title of 160 characters and show special text as plain text
    Given I open an existing chat template
    When I enter a template title of 160 characters
    And I enter "<b>Bye</b> & {{unknown_var}}" as the template "Completion message"
    And I save the chat template
    And I open the chat template again
    Then the template title has 160 characters
    And the template "Completion message" is "<b>Bye</b> & {{unknown_var}}"

  # The site saves the template and shows no error.
  @TEST_AIQO26-794 @negative @known_defect
  Scenario Outline: TC-09 Require an opening message when the bot starts, not <case>
    Given I open an existing chat template
    When I choose "Bot" as the chat initiator
    And I enter "<opening>" as the template "Opening message"
    And I save the chat template
    And I open the chat template again
    Then the chat initiator is "Client"

    Examples:
      | case                 | opening |
      | an empty one         |         |

  @TEST_AIQO26-794 @positive
  Scenario: TC-09 Cancel does not save changes
    Given I note my chat templates
    And I open an existing chat template
    When I enter "QA not saved" as the template "Title"
    And I cancel the chat template changes
    Then I am on the Portal page "/Chats"
    And my chat templates are unchanged

  @TEST_AIQO26-794 @positive
  Scenario Outline: TC-09 Old address "<query>" still opens the editor without the Advanced tab
    Given I open an existing chat template
    When I open the chat template with "<query>"
    Then the template editor opens normally
    And the template editor has the tabs "Template, Links"
    And the template editor has no "Advanced" tab

    Examples:
      | query                |
      | ?tab=advanced        |
      | ?tab=required-fields |
      | ?tab=branch-rules    |

  @TEST_AIQO26-683 @positive
  Scenario: TC-72 Use the menu of a chat template
    Given I note my chat templates
    Then every chat template has one menu button
    When I open the menu of the existing chat template
    Then the open menu offers "Edit (fa-pencil), Delete (fa-trash)"
    And the open menu is drawn above the table
    And the table did not change its size

  @TEST_AIQO26-683 @negative
  Scenario: TC-72 Keep the chat template when I cancel deleting it from the menu
    Given I note my chat templates
    When I choose "Delete" in the menu of the existing chat template
    And I close the question with "Cancel"
    Then my chat templates are unchanged

  @TEST_AIQO26-682 @positive
  Scenario: TC-71 Add, change and delete an email invitation template
    Given I open the Notifications tab of an existing chat template
    Then the notification template "Default email invitation" cannot be deleted
    When I add the email template "QA BDD invitation" with the subject "QA first subject"
    Then I am back on the Notifications tab
    When I change the subject of the email template "QA BDD invitation" to "FIX055 subject"
    Then I am back on the Notifications tab
    And the subject of the email template "QA BDD invitation" is "FIX055 subject"
    When I open the Notifications tab again
    And I delete the email template "QA BDD invitation"
    Then the email template "QA BDD invitation" is listed 0 times
