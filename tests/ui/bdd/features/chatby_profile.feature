@chatby_portal
Feature: User profile and account settings

  Background:
    Given I am signed in to the Portal

  @TEST_AIQO26-786 @positive
  Scenario: TC-01 Save personal and mailing details and use them for billing
    Given I open my profile
    And my billing address is the same as my mailing address
    When I save the profile details of "Anna"
    Then I see the message "Profile saved."
    And I am on the Portal page "/Profile/Main"
    When I open my profile
    Then my profile shows the details of "Anna"
    And the billing address is hidden

  @TEST_AIQO26-786 @positive
  Scenario: TC-01 Save a separate billing address and then go back to the mailing address
    Given I open my profile
    And I save the profile details of "Anna"
    When I choose a separate billing address
    And I save the profile details of "Anna's billing address"
    And I open my profile
    Then the billing address is shown
    And my profile shows the details of "Anna's billing address"
    And my profile shows the details of "Anna"
    When I choose to use my mailing address for billing
    And I save "77 Oak Ave" as my "Mailing Street"
    And I open my profile
    Then the billing address is hidden
    And my "Mailing Street" is "77 Oak Ave"

  @TEST_AIQO26-786 @positive
  Scenario: TC-01 Clear every optional field
    Given I open my profile
    And I save the profile details of "Anna"
    When I save an empty profile
    Then I see the message "Profile saved."
    When I open my profile
    Then every profile field is empty

  @TEST_AIQO26-787 @positive
  Scenario Outline: TC-02 See my own email on <path>
    When I open the Portal page "<path>"
    Then the side menu shows my own email
    When I use a phone-sized screen
    Then the page fits the screen width

    Examples:
      | path           |
      | /Chats         |
      | /Profile/Main  |
      | /Billing/Plans |

  @TEST_AIQO26-787 @positive
  Scenario: TC-02 Use the links in the user settings menu
    When I open the user settings menu
    Then the user settings menu offers "Profile, Subscription, Logout"
    When I open the Portal page "/Chats"
    And I choose "Subscription" in the user settings menu
    Then I am on the Portal page "/Billing/Plans"
    When I choose "Profile" in the user settings menu
    Then I am on the Portal page "/Profile/Main"

  @TEST_AIQO26-787 @negative
  Scenario: TC-02 Profile is closed after logging out
    When I choose "Logout" in the user settings menu
    And I open the Portal page "/Profile/Main"
    Then I have to sign in

  @TEST_AIQO26-787 @negative
  Scenario: TC-02 A user id in the address is ignored
    When I open the Portal page "/Profile/Main?userId=00000000-0000-0000-0000-000000000000"
    Then the side menu shows my own email

  @TEST_AIQO26-788 @negative
  Scenario Outline: TC-03 Reject a <field> that is too long
    Given I open my profile
    And my billing address is different from my mailing address
    When I save <length> characters as my "<field>"
    Then the "<field>" error is "<message>"
    And my "<field>" has <length> characters
    When I open my profile
    Then my "<field>" has 0 characters

    Examples:
      | field           | length | message                                         |
      | First Name      | 151    | First Name must be 150 characters or fewer.      |
      | Last Name       | 151    | Last Name must be 150 characters or fewer.       |
      | Business Name   | 201    | Business Name must be 200 characters or fewer.   |
      | Mailing Street  | 201    | Street must be 200 characters or fewer.          |
      | Mailing City    | 101    | City must be 100 characters or fewer.            |
      | Mailing State   | 51     | State must be 50 characters or fewer.            |
      | Mailing Country | 101    | Country must be 100 characters or fewer.         |
      | Billing City    | 101    | City must be 100 characters or fewer.            |

  @TEST_AIQO26-788 @positive
  Scenario Outline: TC-03 Accept a <field> of the longest allowed length
    Given I open my profile
    When I save <length> characters as my "<field>"
    Then I see the message "Profile saved."
    When I open my profile
    Then my "<field>" has <length> characters

    Examples:
      | field           | length |
      | First Name      | 150    |
      | Last Name       | 150    |
      | Business Name   | 200    |
      | Mailing Street  | 200    |
      | Mailing City    | 100    |
      | Mailing State   | 50     |
      | Mailing Country | 100    |

  @TEST_AIQO26-788 @negative
  Scenario Outline: TC-03 Reject the <field> "<zip>"
    Given I open my profile
    And my billing address is different from my mailing address
    When I save "<zip>" as my "<field>"
    Then the "<field>" error is "ZIP must use 12345 or 12345-6789 format."
    And my "<field>" is "<zip>"

    Examples:
      | field       | zip      |
      | Mailing ZIP | ABCDE    |
      | Mailing ZIP | 1234     |
      | Mailing ZIP | 12345-67 |
      | Billing ZIP | 99999-1  |

  @TEST_AIQO26-788 @negative
  Scenario: TC-03 Reject a ZIP that is too long
    Given I open my profile
    When I save 11 characters as my "Mailing ZIP"
    And I open my profile
    Then my "Mailing ZIP" has 0 characters

  @TEST_AIQO26-788 @positive
  Scenario Outline: TC-03 Accept the ZIP "<zip>"
    Given I open my profile
    When I save "<zip>" as my "Mailing ZIP"
    And I open my profile
    Then my "Mailing ZIP" is "<zip>"

    Examples:
      | zip        |
      | 12345      |
      | 12345-6789 |

  @TEST_AIQO26-788 @negative
  Scenario: TC-03 Reject a forged save request
    Given I open my profile
    When I save the profile without its security token
    Then the request is rejected with status 400
    When I open my profile
    Then my "First Name" is not "Forged"
