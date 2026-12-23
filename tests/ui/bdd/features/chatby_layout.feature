@chatby_portal
Feature: Menu, page width, help buttons and help chat

  @TEST_AIQO26-721 @positive
  Scenario: TC-42 Open the chat sessions from the menu
    Given I am signed in to the Portal
    Then the page does not mention "INSPINIA"
    When I choose "Chat Sessions" in the menu
    Then I am on the Portal page "/ChatSessions"

  @TEST_AIQO26-721 @positive
  Scenario: TC-42 Keep the side menu collapsed on the next page
    Given I am signed in to the Portal
    When I click the menu button in the top bar
    Then the side menu is collapsed
    When I open the Portal page "/Usage"
    Then the side menu is collapsed
    When I click the menu button in the top bar
    And I open the Portal page "/Chats"
    Then the side menu is open

  @TEST_AIQO26-721 @known_defect
  Scenario: TC-42 Show on the menu button what it will do
    Given I am signed in to the Portal
    Then the menu button has the icon "fa-toggle-left"
    When I click the menu button in the top bar
    Then the menu button has the icon "fa-toggle-right"

  @TEST_AIQO26-721 @TEST_AIQO26-749 @negative
  Scenario Outline: TC-42 TC-66 Ask a signed-out visitor to sign in on <path>
    Given I am signed out
    When I open the Portal page "<path>"
    Then I have to sign in

    Examples:
      | path          |
      | /ChatSessions |
      | /Home/Main    |
      | /Chats        |

  @TEST_AIQO26-749 @positive
  Scenario: TC-66 Move a visitor to the secure address
    When I open the Portal page "/Identity/Account/Login" without a secure connection
    Then I end on a secure connection

  @TEST_AIQO26-745 @negative
  Scenario: TC-62 Do not offer the debug panel to a normal user
    Given I am signed in to the Portal
    Then the page does not mention "Service debug"
    And the page does not mention "Debug Panel"

  @TEST_AIQO26-722 @positive
  Scenario: TC-81 Show my email in the menu header
    Given I am signed in to the Portal
    Then the header shows the first 27 characters of an email of 30 characters or more
    And the logo and the user settings show no tap colour and no text selection
    When I open the user settings menu
    Then the user settings menu offers "Profile, Subscription, Logout"

  @TEST_AIQO26-723 @positive
  Scenario Outline: TC-82 Keep <path> readable on a very wide screen
    Given I am signed in to the Portal
    And I use a screen of 2200 pixels wide
    When I open the Portal page "<path>"
    Then the page content is at most 1600 pixels wide and centred
    And the top bar and the footer use the full width
    When I click the menu button in the top bar
    Then the page content is at most 1600 pixels wide and centred

    Examples:
      | path          |
      | /Chats        |
      | /QuickSetup   |
      | /Profile/Main |

  @TEST_AIQO26-723 @positive
  Scenario Outline: TC-82 Fit the page on a screen of <width> pixels
    Given I am signed in to the Portal
    And I use a screen of <width> pixels wide
    When I open the Portal page "/Chats"
    Then the page fits the screen width

    Examples:
      | width |
      | 1366  |
      | 390   |

  @TEST_AIQO26-742 @TEST_AIQO26-743 @positive
  Scenario: TC-84 Read the help of a field
    Given I am signed in to the Portal
    And I open an existing chat template
    And I note the System Prompt
    Then there are help buttons for "Title, Dialog initiator, System Prompt, System Templates, User Templates"
    When I open the help for "Title"
    Then only the help text "This title will be shown to the client at the top of chat window." is shown
    When I open the help for "Dialog initiator"
    Then only the help text "Choose who starts the conversation." is shown
    When I close the help with "Esc key"
    Then no help text is shown
    When I open the help for "Title"
    And I close the help with "click outside"
    Then no help text is shown
    And the System Prompt is unchanged

  @TEST_AIQO26-743 @positive
  Scenario Outline: TC-84 Show a readable help text for <field>
    Given I am signed in to the Portal
    And I open an existing chat template
    When I open the help for "<field>"
    Then one readable help text is shown

    Examples:
      | field            |
      | System Prompt    |
      | System Templates |
      | User Templates   |

  @TEST_AIQO26-743 @positive
  Scenario Outline: TC-84 Open help with the <key> key on a phone
    Given I am signed in to the Portal
    And I open an existing chat template
    And I use a screen of 390 pixels wide
    When I open the help for "Title" with the <key> key
    Then one readable help text is shown
    And the help text stays inside the screen
    And the page fits the screen width

    Examples:
      | key   |
      | Enter |
      | Space |

  @TEST_AIQO26-740 @positive
  Scenario: TC-58 Open the help chat on a portal page
    Given I am signed in to the Portal
    Then the help chat is offered
    When I open the help chat
    Then the help chat starts with its opening text

  @TEST_AIQO26-740 @negative
  Scenario: TC-58 Do not offer the help chat before I sign in
    Given I am signed out
    When I open the Portal page "/Identity/Account/Login"
    Then the help chat is not offered

  @TEST_AIQO26-740 @negative
  Scenario: TC-58 Refuse an empty or too long question
    Given I am signed in to the Portal
    And I open the help chat
    When I send only spaces to the help chat
    Then the help chat refuses it with "Message is required."
    When I send 1001 characters to the help chat
    Then the help chat refuses it with "Message must be 1000 characters or fewer."

  @TEST_AIQO26-740 @known_defect
  Scenario: TC-58 Get an answer from the help chat
    Given I am signed in to the Portal
    And I open the help chat
    When I ask the help chat "What does this page do?"
    Then the help chat answers

  @TEST_AIQO26-740 @TEST_AIQO26-724 @positive
  Scenario: TC-83 Send my question safely and keep it on the next page
    Given I am signed in to the Portal
    And I open the Portal page "/Usage"
    And I open the help chat
    When I ask the help chat "What does this page do?"
    Then my question goes only to the Portal
    And the page details in my question mention "/Usage"
    And the page details in my question hold no secrets
    When I open the Portal page "/Chats"
    And I open the help chat
    Then the help chat still shows my question "What does this page do?"
