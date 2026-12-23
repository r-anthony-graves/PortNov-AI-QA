@chatby_portal
Feature: Chat links

  Background:
    Given I am signed in to the Portal
    And I open the Links tab of an existing chat template

  @TEST_AIQO26-798 @positive
  Scenario: TC-13 Create links with different random codes
    When I create a chat link "QA BDD random A"
    Then the chat link "QA BDD random A" has mode "Reusable", opens "0" and status "Active"
    When I create a chat link "QA BDD random B"
    And I create a chat link "QA BDD random C"
    Then the 3 new chat links have different random codes of 10 letters and digits

  @TEST_AIQO26-798 @negative
  Scenario: TC-13 Keep custom link names for the Business plan
    Then custom link names are off with the note "Custom links are available on Business plan."

  @TEST_AIQO26-799 @positive
  Scenario: TC-14 Count each visitor who enters a reusable link
    Then new links are "Reusable" by default
    Given I create a chat link "QA BDD reusable"
    When a new visitor opens the chat link "QA BDD reusable"
    Then the visitor can enter the chat
    When the visitor enters the chat
    Then the chat link "QA BDD reusable" has mode "Reusable", opens "1" and status "Active"

  @TEST_AIQO26-799 @negative
  Scenario: TC-14 Close a single-use link after one visitor
    Given I create a "SingleUse" chat link "QA BDD single"
    And a new visitor opens the chat link "QA BDD single"
    And the visitor enters the chat
    When a new visitor opens the chat link "QA BDD single"
    Then the visitor only sees "This chat is no longer accepting new sessions."
    And the chat link "QA BDD single" has mode "SingleUse", opens "1 / 1" and status "Limit reached"

  @TEST_AIQO26-799 @negative
  Scenario: TC-14 Close a link when its open limit is reached
    Given I create a chat link "QA BDD limit" with an open limit of 2
    And a new visitor opens the chat link "QA BDD limit"
    And the visitor enters the chat
    And a new visitor opens the chat link "QA BDD limit"
    And the visitor enters the chat
    When a new visitor opens the chat link "QA BDD limit"
    Then the visitor only sees "This chat is no longer accepting new sessions."
    And the chat link "QA BDD limit" has mode "Reusable", opens "2 / 2" and status "Limit reached"

  @TEST_AIQO26-799 @negative
  Scenario Outline: TC-14 Reject an open limit of <limit>
    When I create a chat link "QA BDD wrong limit" with an open limit of <limit>
    Then the open limit is refused
    And there is no chat link "QA BDD wrong limit"

    Examples:
      | limit |
      | 0     |
      | -1    |

  @TEST_AIQO26-799 @positive
  Scenario: TC-14 Turn a link off and on again
    Given I create a chat link "QA BDD switch"
    When I choose "Disable Link" for the chat link "QA BDD switch"
    Then I am asked to confirm "Deactivate this link?"
    When I close the question with "Cancel"
    Then the chat link "QA BDD switch" has mode "Reusable", opens "0" and status "Active"
    When I choose "Disable Link" for the chat link "QA BDD switch"
    And I confirm the change
    Then the chat link "QA BDD switch" has mode "Reusable", opens "0" and status "Inactive"
    When a new visitor opens the chat link "QA BDD switch"
    Then the visitor only sees "This chat is no longer available."
    When a new visitor opens a chat link that does not exist
    Then the visitor only sees "This chat link does not exist or is not available."
    When I choose "Resume Activity" for the chat link "QA BDD switch"
    And I open the Links tab again
    And a new visitor opens the chat link "QA BDD switch"
    Then the visitor can enter the chat

  @TEST_AIQO26-799 @negative
  Scenario: TC-14 Close a link after it is deleted
    Given I create a chat link "QA BDD deleted"
    And a new visitor opens the chat link "QA BDD deleted"
    When I choose "Delete Link" for the chat link "QA BDD deleted"
    And I confirm the change
    Then there is no chat link "QA BDD deleted"
    When a new visitor opens the chat link "QA BDD deleted"
    Then the visitor only sees "This chat link does not exist or is not available."

  @TEST_AIQO26-800 @positive
  Scenario: TC-15 Protect a link with a password, change it and remove it
    Given I create a chat link "QA BDD password" with the password "Secret#123"
    Then the password of the chat link "QA BDD password" is "Enabled"
    And the Links tab does not show "Secret#123"
    When a new visitor opens the chat link "QA BDD password"
    Then the visitor must give a password
    When the visitor enters the password "wrong-pass"
    Then the visitor sees "Invalid password."
    When the visitor enters the password "Secret#123"
    Then the visitor can enter the chat
    When I change the password of the chat link "QA BDD password" to "NewSecret#456"
    And a new visitor opens the chat link "QA BDD password"
    And the visitor enters the password "Secret#123"
    Then the visitor sees "Invalid password."
    When the visitor enters the password "NewSecret#456"
    Then the visitor can enter the chat
    When I remove the password of the chat link "QA BDD password"
    Then the password of the chat link "QA BDD password" is "Off"
    When a new visitor opens the chat link "QA BDD password"
    Then the visitor can enter the chat

  @TEST_AIQO26-800 @positive
  Scenario: TC-15 See and download the QR code of a link
    Given I create a chat link "QA BDD QR"
    When I choose "Create QR" for the chat link "QA BDD QR"
    Then the QR code window shows the address of the chat link "QA BDD QR"
    And the QR code downloads as a PNG picture
    When I close the QR code window
    Then the chat link "QA BDD QR" has mode "Reusable", opens "0" and status "Active"

  @TEST_AIQO26-800 @negative
  Scenario: TC-15 Do not offer a QR code for a link that is off
    Given I create a chat link "QA BDD QR off"
    When I choose "Disable Link" for the chat link "QA BDD QR off"
    And I confirm the change
    Then "Create QR" is not offered for the chat link "QA BDD QR off"

  @TEST_AIQO26-695 @negative
  Scenario: TC-78 Show an error when the QR code picture cannot be loaded
    Given I create a chat link "QA BDD QR error"
    When I choose "Create QR" for the chat link "QA BDD QR error"
    Then the QR code window shows no error
    When the QR code picture cannot be loaded
    Then the QR code window shows an error
    When I close the QR code window
    And I choose "Create QR" for the chat link "QA BDD QR error"
    Then the QR code window shows the address of the chat link "QA BDD QR error"
    And the QR code window shows no error

  @TEST_AIQO26-696 @positive
  Scenario: TC-79 Turn the password switch on
    When I click the password switch for a new link
    Then the password switch is on and the password box is shown
    When I click the password switch for a new link
    Then the password switch is off

  @TEST_AIQO26-696 @known_defect
  Scenario: TC-79 Hide the password box while the password switch is off
    Then the password switch is off
    And the password box is hidden

  @TEST_AIQO26-696 @positive
  Scenario: TC-79 Edit a link in a window
    Given I create a chat link "QA BDD edit"
    When I type the new name "QA BDD edited" for the chat link "QA BDD edit" but cancel
    Then there is no chat link "QA BDD edited"
    When I rename the chat link "QA BDD edit" to "QA BDD edited"
    Then the chat link "QA BDD edited" has mode "Reusable", opens "0" and status "Active"
    And the open limit of the chat link "QA BDD edited" cannot be changed in the mode "SingleUse"

  @TEST_AIQO26-697 @positive
  Scenario: TC-80 Find every link action in one menu
    Given I create a chat link "QA BDD menu"
    When I open the menu of the chat link "QA BDD menu"
    Then the open menu offers "Send Link (fa-paper-plane), Create QR (fa-qrcode), Edit Link (fa-pencil), Regenerate (fa-refresh), Disable Link (fa-pause), Delete Link (fa-trash)"
    And the open menu is drawn above the table

  @TEST_AIQO26-697 @positive
  Scenario: TC-80 Give a link a new address only after I confirm
    Given I create a chat link "QA BDD regenerate"
    And I note the address of the chat link "QA BDD regenerate"
    When I choose "Regenerate" for the chat link "QA BDD regenerate"
    And I close the question with "Cancel"
    Then the address of the chat link "QA BDD regenerate" is unchanged
    When I choose "Regenerate" for the chat link "QA BDD regenerate"
    And I confirm the change
    Then the address of the chat link "QA BDD regenerate" is new

  @TEST_AIQO26-697 @negative
  Scenario: TC-80 Do not offer to send a link that is off
    Given I create a chat link "QA BDD off"
    When I choose "Disable Link" for the chat link "QA BDD off"
    And I confirm the change
    Then "Send Link" is not offered for the chat link "QA BDD off"
