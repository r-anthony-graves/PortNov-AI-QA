@login_chatby
Feature: Chatby portal login

  # $CHATBY_EMAIL and $CHATBY_PASSWORD are read from .env, so no real login is stored here.
  Scenario Outline: Log in with <case>
    Given I go to url "https://platform-test.chatby.link"
    Then I should see the page title is exactly "Portal - Log in"
    When I fill element using css "#Input_Email" with value "<email>"
    And I fill element using css "#Input_Password" with value "<password>"
    And I click on element using css "#login-submit"
    And I wait for text "<message>" to appear in element using css "<area>"
    Then I should see the page title is exactly "<title>"
    And I should see the current URL is exactly "https://platform-test.chatby.link<path>"
    And I should see element using css "#side-menu" count is exactly <menus>

    @positive
    Examples: Accepted
      | case            | email         | password         | area       | message   | title     | path | menus |
      | a valid account | $CHATBY_EMAIL | $CHATBY_PASSWORD | #side-menu | Dashboard | Dashboard | /    | 1     |

    @negative
    Examples: Rejected
      | case                | email                      | password       | area                       | message                | title           | path                                     | menus |
      | a wrong password    | $CHATBY_EMAIL              | Wrong.Pass123! | .validation-summary-errors | Invalid login attempt. | Portal - Log in | /Identity/Account/Login?ReturnUrl=%2F    | 0     |
      | an unknown account  | not-registered@example.com | Wrong.Pass123! | .validation-summary-errors | Invalid login attempt. | Portal - Log in | /Identity/Account/Login?ReturnUrl=%2F    | 0     |
