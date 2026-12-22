@chatby_api
Feature: ChatBy.Link Management API
  Each scenario makes its own test data and deletes it at the end, so any scenario can run alone.

  @TEST_AIQO26-1105 @positive
  Scenario: CB-API-TC-05 Create, list, get and update a chat template
    Given I use the "ChatBy.Link" API with a valid key
    When I create a chat template
    Then the response status is 200
    When I send GET "/api/v1/chat-templates?Page=1&PageSize=20"
    Then the response status is 200
    And the response field "page" is 1
    When I send GET "/api/v1/chat-templates/{{templateId}}"
    Then the response status is 200
    When I send PUT "/api/v1/chat-templates/{{templateId}}" with the body:
      """
      {"title": "{{unique}} (updated)", "dialogInitiator": "Client", "systemPrompt": "You are a test assistant."}
      """
    Then the response status is 200

  @TEST_AIQO26-1106 @negative
  Scenario Outline: CB-API-TC-06 Chat template without required fields is rejected on <method>
    Given I use the "ChatBy.Link" API with a valid key
    And I have created a chat template
    When I send <method> "<path>" with the body:
      """
      {}
      """
    Then the response status is 400
    And the response field "code" is "validation_failed"

    Examples:
      | method | path |
      | POST   | /api/v1/chat-templates |
      | PUT    | /api/v1/chat-templates/{{templateId}} |

  @TEST_AIQO26-1107 @positive
  Scenario: CB-API-TC-07 Create, list, get, update and switch a chat link
    Given I use the "ChatBy.Link" API with a valid key
    And I have created a chat template
    When I create a chat link
    Then the response status is 200
    When I send GET "/api/v1/chat-templates/{{templateId}}/links?Page=1&PageSize=20"
    Then the response status is 200
    When I send GET "/api/v1/chat-templates/{{templateId}}/links/{{linkId}}"
    Then the response status is 200
    When I send PUT "/api/v1/chat-templates/{{templateId}}/links/{{linkId}}" with the body:
      """
      {"usageMode": "Reusable", "displayName": "QA BDD link (updated)", "passwordProtected": false}
      """
    Then the response status is 200
    When I send POST "/api/v1/chat-templates/{{templateId}}/links/{{linkId}}/deactivate"
    Then the response status is 200
    When I send POST "/api/v1/chat-templates/{{templateId}}/links/{{linkId}}/activate"
    Then the response status is 200
    When I send POST "/api/v1/chat-templates/{{templateId}}/links/{{linkId}}/regenerate"
    Then the response status is 200

  @TEST_AIQO26-1108 @negative
  Scenario Outline: CB-API-TC-08 Chat link without required fields is rejected on <method>
    Given I use the "ChatBy.Link" API with a valid key
    And I have created a chat template
    And I have created a chat link
    When I send <method> "/api/v1/chat-templates/{{templateId}}/links<link>" with the body:
      """
      {}
      """
    Then the response status is 400
    And the response field "code" is "validation_failed"

    Examples:
      | method | link |
      | POST   | |
      | PUT    | /{{linkId}} |

  @TEST_AIQO26-1109 @negative
  Scenario: CB-API-TC-09 Empty update keeps the password and the open limit
    Given I use the "ChatBy.Link" API with a valid key
    And I have created a chat template
    And I have created a chat link with a password and an open limit of 5
    When I send PUT "/api/v1/chat-templates/{{templateId}}/links/{{linkId}}" with the body:
      """
      {}
      """
    And I send GET "/api/v1/chat-templates/{{templateId}}/links/{{linkId}}"
    Then the response status is 200
    And the response field "passwordProtected" is true
    And the response field "openLimit" is 5

  @TEST_AIQO26-1110 @positive
  Scenario: CB-API-TC-10 Create response returns an https address
    Given I use the "ChatBy.Link" API with a valid key
    When I create a chat template
    Then the response header "Location" starts with "https://"

  @TEST_AIQO26-1111 @positive
  Scenario Outline: CB-API-TC-11 Read a chat session's <part>
    Given I use the "ChatBy.Link" API with a valid key
    And the account has a chat session
    When I send GET "/api/v1/chat-sessions/{{sessionId}}<path>"
    Then the response status is 200

    Examples:
      | part            | path |
      | details         | |
      | messages        | /messages?Page=1&PageSize=20 |
      | structured data | /structured-data |

  @TEST_AIQO26-1112 @negative
  Scenario Outline: CB-API-TC-12 <method> <path> without an API key is refused
    Given I use the "ChatBy.Link" API without a key
    When I send <method> "/api/v1<path>"
    Then the response status is 401

    Examples:
      | method | path |
      | GET    | /chat-templates |
      | POST   | /chat-templates |
      | GET    | /chat-templates/00000000-0000-0000-0000-000000000000 |
      | PUT    | /chat-templates/00000000-0000-0000-0000-000000000000 |
      | DELETE | /chat-templates/00000000-0000-0000-0000-000000000000 |
      | GET    | /chat-templates/00000000-0000-0000-0000-000000000000/links |
      | POST   | /chat-templates/00000000-0000-0000-0000-000000000000/links |
      | GET    | /chat-templates/00000000-0000-0000-0000-000000000000/links/00000000-0000-0000-0000-000000000000 |
      | PUT    | /chat-templates/00000000-0000-0000-0000-000000000000/links/00000000-0000-0000-0000-000000000000 |
      | DELETE | /chat-templates/00000000-0000-0000-0000-000000000000/links/00000000-0000-0000-0000-000000000000 |
      | POST   | /chat-templates/00000000-0000-0000-0000-000000000000/links/00000000-0000-0000-0000-000000000000/activate |
      | POST   | /chat-templates/00000000-0000-0000-0000-000000000000/links/00000000-0000-0000-0000-000000000000/deactivate |
      | POST   | /chat-templates/00000000-0000-0000-0000-000000000000/links/00000000-0000-0000-0000-000000000000/regenerate |
      | GET    | /chat-sessions |
      | GET    | /chat-sessions/00000000-0000-0000-0000-000000000000 |
      | GET    | /chat-sessions/00000000-0000-0000-0000-000000000000/messages |
      | GET    | /chat-sessions/00000000-0000-0000-0000-000000000000/structured-data |

  # DEF-001: the code is "api_key_invalid". The status is checked for all 17 requests above.
  @TEST_AIQO26-1112 @negative @known_defect
  Scenario: CB-API-TC-12 Refused request has the documented error code
    Given I use the "ChatBy.Link" API without a key
    When I send GET "/api/v1/chat-templates"
    Then the response field "code" is "unauthorized"

  @TEST_AIQO26-1113 @positive
  Scenario: CB-API-TC-13 Delete a chat link and its chat template
    Given I use the "ChatBy.Link" API with a valid key
    And I have created a chat template
    And I have created a chat link
    Then deleting the chat link and the chat template succeeds
