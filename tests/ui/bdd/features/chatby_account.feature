@chatby_portal
Feature: Registration, sign-in and logout

  @TEST_AIQO26-667 @positive
  Scenario: TC-16 See the registration form while signed out
    Given I open the registration page
    Then the registration form shows "Email, Password, Confirm password"

  @TEST_AIQO26-667 @negative
  Scenario: TC-16 Reject an empty registration form
    Given I open the registration page
    When I submit the registration form empty
    Then the registration form refuses "Email, Password, Confirm password"
    And I am still on the registration page

  @TEST_AIQO26-667 @negative
  Scenario: TC-16 Reject a badly formed email
    Given I open the registration page
    When I register with email "qa.invalid", password "Example#123" and confirmation "Example#123"
    Then the registration form refuses "Email"
    And I am still on the registration page

  @TEST_AIQO26-667 @negative
  Scenario: TC-16 Reject two different passwords
    Given I open the registration page
    When I register with email "not-registered@example.com", password "Example#123" and confirmation "Different#123"
    Then I am still on the registration page
    And the registration form explains the problem

  @TEST_AIQO26-668 @negative
  Scenario: TC-17 Refuse an empty login form
    Given I open the Portal page "/Chats"
    Then I have to sign in
    When I submit the login form empty
    Then the login form asks for "email, password"
    And I have to sign in

  @TEST_AIQO26-668 @negative
  Scenario Outline: TC-17 Show the same error for <user>
    Given I open the Portal page "/Chats"
    When I try to sign in as "<user>" with a wrong password
    Then the login error does not say whether the account exists
    And I have to sign in

    Examples:
      | user                 |
      | my account           |
      | an unregistered user |

  @TEST_AIQO26-668 @positive
  Scenario: TC-17 Return to the page I asked for after signing in
    Given I open the Portal page "/Chats"
    When I sign in with my account
    Then I am on the Portal page "/Chats"

  @TEST_AIQO26-668 @positive
  Scenario: TC-17 Log out from the top bar while editing a chat template
    Given I am signed in to the Portal
    And I open an existing chat template
    When I log out from the top bar
    And I open the Portal page "/Chats"
    Then I have to sign in
    When I sign in with my account
    Then I am on the Portal page "/Chats"

  @TEST_AIQO26-668 @positive
  Scenario: TC-17 Log out from the user settings menu while editing a chat template
    Given I am signed in to the Portal
    And I open an existing chat template
    When I choose "Logout" in the user settings menu
    And I open the Portal page "/Chats"
    Then I have to sign in
    When I sign in with my account
    Then I am on the Portal page "/Chats"

  @TEST_AIQO26-669 @positive
  Scenario Outline: TC-18 Offer Google sign-in on <path>
    Given I open the Portal page "<path>"
    Then I can continue with Google

    Examples:
      | path                       |
      | /Identity/Account/Login    |
      | /Identity/Account/Register |

  @TEST_AIQO26-669 @negative
  Scenario: TC-18 Leave Google without signing in
    Given I open the registration page
    When I continue with Google
    Then I am on the website "accounts.google.com"
    When I open the Portal page "/Chats"
    Then I have to sign in

  # Whether the new account keeps the campaign is not checked, because that needs a real registration.
  @TEST_AIQO26-746 @positive
  Scenario: TC-63 Remember the campaign that brought a visitor
    Given I open the registration page
    Then no campaign is remembered
    When I open the registration page from the campaign "utm_source=google&utm_campaign=test&gclid=abc"
    Then the registration form shows "Email, Password, Confirm password"
    And the registration page does not show the campaign
    And the campaign is remembered where page scripts cannot read it
    When I open the registration page from the campaign "utm_campaign=test2"
    Then the remembered campaign is updated
