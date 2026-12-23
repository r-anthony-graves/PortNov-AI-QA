@chatby_portal
Feature: Prompt editor and reusable prompts

  Background:
    Given I am signed in to the Portal
    And I open an existing chat template

  @TEST_AIQO26-795 @positive
  Scenario: TC-10 Switch the System Prompt between view and edit
    Then the System Prompt is in view mode
    And the System Prompt editor is 400 pixels high
    When I click View/Edit
    Then the System Prompt is in edit mode
    When I enter the System Prompt "QA prompt line 1"
    And I click View/Edit
    Then the System Prompt is in view mode
    And the System Prompt is "QA prompt line 1"

  @TEST_AIQO26-795 @positive
  Scenario Outline: TC-10 Hide the <button> button in the toolbar
    When I click View/Edit
    Then the editor toolbar has no "<button>" button

    Examples:
      | button   |
      | URL/Link |
      | Image    |
      | Quote    |

  @TEST_AIQO26-795 @negative
  Scenario: TC-10 Make unsafe code harmless in the preview
    When I enter a System Prompt with unsafe code
    And I click View/Edit
    Then the preview shows the heading "Heading"
    And the preview holds no active code

  @TEST_AIQO26-795 @negative
  Scenario: TC-10 Keep the System Prompt when saving is rejected
    When I enter the System Prompt "QA prompt line 1"
    And I enter "" as the template "Title"
    And I save the chat template
    Then the template editor shows the error "The Title field is required."
    And the System Prompt is "QA prompt line 1"
    When I enter "QA FA05 Editor" as the template "Title"
    And I choose "Bot" as the chat initiator
    And I enter "Hello" as the template "Opening message"
    And I save the chat template
    And I open the chat template again
    Then the System Prompt is "QA prompt line 1"
    And the template "Opening message" is "Hello"
    And the System Prompt is in view mode

  @TEST_AIQO26-795 @positive
  Scenario: TC-10 Fit the editor on a phone
    When I use a phone-sized screen
    Then the page fits the screen width

  @TEST_AIQO26-796 @positive
  Scenario: TC-11 List the system templates
    Then the System Templates list starts with "Select system template" and then "General - Contact request"

  @TEST_AIQO26-796 @negative
  Scenario Outline: TC-11 Keep my prompt when I answer with "<how>"
    When I enter the System Prompt "My custom prompt"
    And I choose the system template "General - Contact request"
    Then I am asked to confirm "The current System Prompt text will be replaced by the selected template."
    When I close the question with "<how>"
    Then the System Prompt is "My custom prompt"

    Examples:
      | how           |
      | Cancel        |
      | Esc key       |
      | close button  |
      | click outside |

  @TEST_AIQO26-796 @positive
  Scenario: TC-11 Load a system template, change it and save
    When I enter the System Prompt "My custom prompt"
    And I choose the system template "General - Contact request"
    And I confirm
    Then the System Prompt was replaced and no longer holds "My custom prompt"
    When I add " EDITED" to the System Prompt
    And I save the chat template
    And I open the chat template again
    Then the System Prompt is unchanged
    And the System Prompt is in view mode

  @TEST_AIQO26-797 @positive
  Scenario: TC-12 Save a prompt and load it later
    Then Load is not available until I pick a saved prompt
    When I enter the System Prompt "User prompt A"
    And I save the current prompt as "QA BDD follow-up"
    Then I see the message "User template saved."
    And the System Prompt is "User prompt A"
    When I open the chat template again
    Then the saved prompt "QA BDD follow-up" is listed 1 times
    When I enter the System Prompt "Other prompt"
    And I load the saved prompt "QA BDD follow-up"
    And I close the question with "Cancel"
    Then the System Prompt is "Other prompt"
    When I load the saved prompt "QA BDD follow-up"
    And I confirm
    Then the System Prompt is "User prompt A"

  @TEST_AIQO26-797 @negative
  Scenario Outline: TC-12 Reject the prompt name "<name>"
    When I enter the System Prompt "User prompt A"
    And I try to save the current prompt as "<name>"
    Then the prompt name error is "Template name is required."
    And the System Prompt is "User prompt A"

    Examples:
      | name |
      |      |

  @TEST_AIQO26-797 @negative
  Scenario: TC-12 Reject a prompt name of 161 characters
    When I enter the System Prompt "User prompt A"
    And I try to save the current prompt with a name of 161 characters
    Then the prompt name error is "Template name must be 160 characters or fewer."

  @TEST_AIQO26-797 @negative
  Scenario: TC-12 Reject a prompt name that is already used
    Given I save the current prompt as "QA BDD follow-up"
    When I open the chat template again
    And I try to save the current prompt as "QA BDD follow-up"
    Then the prompt name error is "A user template with this name already exists."
    And the saved prompt "QA BDD follow-up" is listed 1 times

  @TEST_AIQO26-797 @positive
  Scenario: TC-12 Ask before replacing the selected saved prompt
    Given I save the current prompt as "QA BDD follow-up"
    When I save the current prompt over the selected one
    Then I am asked to confirm "Replace "QA BDD follow-up" with the current System Prompt."
    When I close the question with "Cancel"
    Then the saved prompt "QA BDD follow-up" is listed 1 times

  @TEST_AIQO26-797 @TEST_AIQO26-691 @positive
  Scenario: TC-12 Delete a saved prompt only after I confirm
    Given I note the System Prompt
    And I save the current prompt as "QA BDD follow-up"
    When I ask to delete the saved prompt "QA BDD follow-up"
    Then I am asked to confirm "Delete "QA BDD follow-up" from User Templates?"
    When I close the question with "Cancel"
    Then the saved prompt "QA BDD follow-up" is listed 1 times
    When I ask to delete the saved prompt "QA BDD follow-up"
    And I confirm
    Then the saved prompt "QA BDD follow-up" is removed from the list
    When I open the chat template again
    Then the saved prompt "QA BDD follow-up" is listed 0 times
    And the System Prompt is unchanged

  @TEST_AIQO26-678 @TEST_AIQO26-685 @positive
  Scenario: TC-74 System templates have clean and ordered instructions
    Then no system template mentions "prompt_section_version"
    And no system template mentions "fb053-runtime-v1"
    And every system template has these parts in order
      | part                                 |
      | Reliability rules                    |
      | Machine-readable server declarations |
      | Maintain structured business data    |
      | ### Dialog Settings ###              |
    And the system template "General - Contact request" says that a calendar is "false"
    And the system template "General - Schedule consultation" says that a calendar is "true"

  @TEST_AIQO26-689 @positive
  Scenario: TC-75 Colour code in the preview and keep line breaks
    When I enter a System Prompt with code blocks
    And I click View/Edit
    Then the preview keeps the line break
    And the preview colours the "json" code
    And the preview shows the "xyz" code as plain text "<b>x</b>"
    And the preview has 5 pixels of space inside
    And the scripts of the preview come from the Portal itself

  @TEST_AIQO26-690 @positive
  Scenario: TC-76 Mark text as code with the toolbar
    When I click View/Edit
    Then the editor toolbar has a "Code" button
    When I enter the System Prompt "sample"
    And I select the whole System Prompt
    And I use the toolbar button "Code"
    Then the System Prompt is "`sample`"

  @TEST_AIQO26-690 @negative
  Scenario Outline: TC-76 The keys <keys> do not add a hidden format
    When I enter the System Prompt "sample"
    And I select the whole System Prompt
    And I press "<keys>" in the System Prompt
    Then the System Prompt is "sample"

    Examples:
      | keys      |
      | Control+l |
      | Control+g |
      | Control+q |
