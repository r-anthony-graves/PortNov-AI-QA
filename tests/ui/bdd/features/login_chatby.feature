@login_chatby
Feature: Chatby portal login

  @positive
  Scenario: Registered user logs in with valid credentials
    Given I go to url "https://platform-test.chatby.link"
    Then I should see the page title is exactly "Portal - Log in"
    When I fill element using css "#Input_Email" with value "artem.oganesyan+aiqa@gmail.com"
    And I fill element using css "#Input_Password" with value "Test.2025!"
    And I click on element using css "#login-submit"
    Then I should see the page title is exactly "Dashboard"
    And I should see the current URL is exactly "https://platform-test.chatby.link/"
    And I should see any element using css "#side-menu"
    And I should see any element using xpath "//h2[text()='Dashboard']"

  @negative
  Scenario: Registered user cannot log in with a wrong password
      Given I go to url "https://platform-test.chatby.link"
    Then I should see the page title is exactly "Portal - Log in"
    When I fill element using css "#Input_Email" with value "artem.oganesyan+aiqa@gmail.com"
    And I fill element using css "#Input_Password" with value "Wrong.Pass123!"
    And I click on element using css "#login-submit"
    And I wait for text "Invalid login attempt." to appear in element using css ".validation-summary-errors"
    Then I should see the page title is exactly "Portal - Log in"
    And I should see the current URL contains "/Identity/Account/Login"
    And I should not see any element using css "#side-menu"
