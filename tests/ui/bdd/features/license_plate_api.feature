@image_ai @license_plate
Feature: License plate reading (detect-text API)
  The plate number is the tallest line of text. Only spaces, dashes and dots are ignored.
  The confidence is the lowest confidence among the plate's words.

  @TEST_AIQO26-1133 @positive
  Scenario: LP-TC-01 Full plate value is returned for a clean photo
    Given I use the "image AI" API with a valid key
    When I ask the API to read the text on "kansas.png"
    Then the response status is 200
    And the plate number is "038ADQ2"
    And the plate confidence is at least 90
    And the plate "038ADQ2" is on one line only

  @TEST_AIQO26-1134 @positive @known_defect
  Scenario: LP-TC-02 Tightly cropped plate is returned as one value
    Given I use the "image AI" API with a valid key
    When I ask the API to read the text on "california.jpg"
    Then the response status is 200
    And the plate number is "9JRI205"
    And the plate "9JRI205" is on one line only
    And the plate confidence is at least 90

  @TEST_AIQO26-1135 @positive @known_defect
  Scenario: LP-TC-03 Plate with artwork behind the characters is returned in full
    Given I use the "image AI" API with a valid key
    When I ask the API to read the text on "pennsylvania.png"
    Then the response status is 200
    And the plate number is "ABC1234"
    And the plate confidence is at least 90

  @TEST_AIQO26-1136 @positive @known_defect
  Scenario: LP-TC-04 Plate line contains no stray characters
    Given I use the "image AI" API with a valid key
    When I ask the API to read the text on "newyork.png"
    Then the response status is 200
    And the plate number is "234CPA"
    And the plate confidence is at least 90
    And the whole plate line is "234CPA"

  @TEST_AIQO26-1137 @positive
  Scenario Outline: LP-TC-05 Blank border restores the full reading of <plate>
    Given I use the "image AI" API with a valid key
    When I ask the API to read the text on "<photo>"
    And I ask the API to read the text on "<bordered photo>"
    Then every response status is 200
    And the plate number is "<plate>"
    And the plate confidence is at least 90
    And the last plate confidence is higher than the first

    Examples:
      | photo            | bordered photo          | plate   |
      | california.jpg   | california-border.png   | 9JRI205 |
      | pennsylvania.png | pennsylvania-border.png | ABC1234 |

  @TEST_AIQO26-1138 @positive
  Scenario Outline: LP-TC-06 Character <position> on <photo> is read as "<character>"
    Given I use the "image AI" API with a valid key
    When I ask the API to read the text on "<photo>"
    Then the response status is 200
    And character <position> of the plate is "<character>"

    Examples:
      | photo                 | position | character |
      | california-border.png | 4        | I         |
      | kansas.png            | 1        | 0         |
      | kansas.png            | 6        | Q         |

  @TEST_AIQO26-1139 @positive
  Scenario: LP-TC-07 Confidence at the threshold boundary
    Given I use the "image AI" API with a valid key
    When I ask the API to read the text on "kansas.png"
    Then the response status is 200
    And a minimum -0.01 from the plate confidence passes
    And a minimum 0 from the plate confidence passes
    And a minimum +0.01 from the plate confidence fails

  @TEST_AIQO26-1140 @positive
  Scenario: LP-TC-08 Confidence is stable for repeated requests
    Given I use the "image AI" API with a valid key
    And I have the photo "kansas.png"
    When I send POST "/api/Image/detect-text" 5 times with the body:
      """
      {"base64Image": "{{photo:kansas.png}}"}
      """
    Then every response status is 200
    And every plate number is "038ADQ2"
    And the plate confidences differ by at most 0.5

  @TEST_AIQO26-1141 @positive
  Scenario: LP-TC-09 Scribbles do not change the reading
    Given I use the "image AI" API with a valid key
    When I ask the API to read the text on "kansas.png"
    And I ask the API to read the text on "kansas copy.png"
    And I ask the API to read the text on "kansas copy 2.png"
    Then every response status is 200
    And every plate number is "038ADQ2"
    And every plate confidence is at least 90
    And the plate confidences differ by at most 5

  @TEST_AIQO26-1142 @positive
  Scenario Outline: LP-TC-10 Plate <change> is still read in full
    Given I use the "image AI" API with a valid key
    And I have a copy of "kansas.png" <change>, called "changed"
    When I ask the API to read the text on "changed"
    Then the response status is 200
    And the plate number is "038ADQ2"
    And the plate confidence is at least 90

    Examples:
      | change               |
      | rotated 10 degrees   |
      | rotated 90 degrees   |
      | scaled to 50 percent |
      | scaled to 25 percent |
      | blurred              |
      | darkened             |

  @TEST_AIQO26-1142 @negative
  Scenario: LP-TC-10 Hidden characters are not invented
    Given I use the "image AI" API with a valid key
    And I have a copy of "kansas.png" with the left third covered, called "covered"
    When I ask the API to read the text on "covered"
    Then the response status is 200
    And the plate number is not "038ADQ2"

  @TEST_AIQO26-1143 @positive
  Scenario: LP-TC-11 PNG and JPEG give the same value
    Given I use the "image AI" API with a valid key
    And I have a copy of "kansas.png" saved as JPEG, called "jpeg"
    When I ask the API to read the text on "kansas.png"
    And I ask the API to read the text on "jpeg"
    Then every response status is 200
    And every plate number is "038ADQ2"
    And every plate confidence is at least 90

  @TEST_AIQO26-1144 @positive
  Scenario: LP-TC-12 Response structure of a successful detection
    Given I use the "image AI" API with a valid key
    When I ask the API to read the text on "kansas.png"
    Then the response status is 200
    And the response type is "application/json"
    And every text detection has the documented structure

  @TEST_AIQO26-1145 @negative
  Scenario: LP-TC-13 Photo without text returns an empty result
    Given I use the "image AI" API with a valid key
    And I have a blank photo of 600 by 300 pixels, called "blank"
    When I ask the API to read the text on "blank"
    Then the response status is 200
    And the response list has 0 items
    And no plate number is read

  @TEST_AIQO26-1146 @negative
  Scenario: LP-TC-14 Request without an API key is rejected
    Given I use the "image AI" API without a key
    When I ask the API to read the text on "kansas.png"
    Then the response status is 401
    And the response text contains "API Key was not provided."
    When I empty the key header
    And I ask the API to read the text on "kansas.png"
    Then the response status is 401

  @TEST_AIQO26-1147 @negative
  Scenario: LP-TC-15 Request with an invalid API key is rejected
    Given I use the "image AI" API with the key "invalid-key-123"
    When I ask the API to read the text on "kansas.png"
    Then the response status is 401
    And the response text contains "Unauthorized client."

  @TEST_AIQO26-1147 @negative
  Scenario: LP-TC-15 Almost correct API key is rejected
    Given I use the "image AI" API with a valid key
    When I change the last character of the key
    And I ask the API to read the text on "kansas.png"
    Then the response status is 401
    And the response text contains "Unauthorized client."
    # The API may trim a space after the key, so both answers are allowed.
    When I add a space after the key
    And I ask the API to read the text on "kansas.png"
    Then the response status is one of 200, 401

  @TEST_AIQO26-1148 @negative
  Scenario Outline: LP-TC-16 API key in the <header> header is not accepted
    Given I use the "image AI" API with a valid key
    When I move the key to the header "<header>"
    And I ask the API to read the text on "kansas.png"
    Then the response status is 401
    And the response text contains "API Key was not provided."

    Examples:
      | header        |
      | Authorization |
      | ApiKey        |

  @TEST_AIQO26-1148 @negative
  Scenario: LP-TC-16 API key in the web address is not accepted
    Given I use the "image AI" API with a valid key
    When I move the key to the query parameter "apiKey"
    And I ask the API to read the text on "kansas.png"
    Then the response status is 401
    And the response text contains "API Key was not provided."

  @TEST_AIQO26-1149 @TEST_AIQO26-1151 @negative
  Scenario Outline: <case> is rejected
    Given I use the "image AI" API with a valid key
    When I send POST "/api/Image/detect-text" with the body:
      """
      <body>
      """
    Then the response status is 400

    Examples:
      | case                          | body                        |
      | LP-TC-17 Missing base64Image  | {}                          |
      | LP-TC-17 Null base64Image     | {"base64Image": null}       |
      | LP-TC-19 Number as the photo  | {"base64Image": 12345}      |
      | LP-TC-19 List as the photo    | {"base64Image": ["abc"]}    |
      | LP-TC-19 Broken JSON          | {"base64Image": "abc"       |

    @known_defect
    Examples: Known defect
      | case                          | body                        |
      | LP-TC-17 Empty base64Image    | {"base64Image": ""}         |

  @TEST_AIQO26-1149 @negative
  Scenario: LP-TC-17 Request without a body is rejected
    Given I use the "image AI" API with a valid key
    When I send POST "/api/Image/detect-text"
    Then the response status is one of 400, 415

  @TEST_AIQO26-1150 @negative @known_defect
  Scenario Outline: LP-TC-18 <case> is rejected
    Given I use the "image AI" API with a valid key
    And I have the photo "kansas.png"
    When I send POST "/api/Image/detect-text" with the body:
      """
      {"base64Image": "<value>"}
      """
    Then the response does not reveal internal details
    And the response status is one of <statuses>

    Examples:
      | case                     | value                                        | statuses |
      | Text that is not base64  | not-base64!!                                 | 400      |
      | Base64 of a text file    | aGVsbG8gd29ybGQ=                             | 400, 422 |
      | Half of a photo          | {{half photo:kansas.png}}                    | 400, 422 |
      | Photo with a data prefix | data:image/png;base64,{{photo:kansas.png}}   | 200, 400 |

  @TEST_AIQO26-1151 @negative
  Scenario: LP-TC-19 Unknown property is ignored or rejected
    Given I use the "image AI" API with a valid key
    And I have the photo "kansas.png"
    When I send POST "/api/Image/detect-text" with the body:
      """
      {"base64Image": "{{photo:kansas.png}}", "extra": 1}
      """
    Then the response status is one of 200, 400

  @TEST_AIQO26-1152 @positive
  Scenario: LP-TC-20 Photo just under 5 MB is read
    Given I use the "image AI" API with a valid key
    And I have a 4.9 MB JPEG copy of "kansas.png", called "large"
    When I ask the API to read the text on "large"
    Then the response status is 200
    And the plate number is "038ADQ2"

  @TEST_AIQO26-1152 @negative @known_defect
  Scenario Outline: LP-TC-20 Photo of <size> MB is rejected and the API keeps working
    Given I use the "image AI" API with a valid key
    And I have a <size> MB JPEG copy of "kansas.png", called "too large"
    When I ask the API to read the text on "too large"
    Then the response status is one of 400, 413
    And every response arrives within 30 seconds
    When I ask the API to read the text on "kansas.png"
    Then the response status is 200

    Examples:
      | size |
      | 5.1  |
      | 15   |

  @TEST_AIQO26-1152 @negative
  Scenario: LP-TC-20 Tiny photo does not crash the API
    Given I use the "image AI" API with a valid key
    And I have a blank photo of 10 by 10 pixels, called "tiny"
    When I ask the API to read the text on "tiny"
    Then the response status is one of 200, 400, 422

  @TEST_AIQO26-1153 @negative
  Scenario: LP-TC-21 GET is not allowed
    Given I use the "image AI" API with a valid key
    When I send GET "/api/Image/detect-text"
    Then the response status is 405

  @TEST_AIQO26-1153
  Scenario Outline: LP-TC-21 Content type <type> returns <status>
    Given I use the "image AI" API with a valid key
    And I have the photo "kansas.png"
    When I send POST "/api/Image/detect-text" as "<type>" with the body:
      """
      {"base64Image": "{{photo:kansas.png}}"}
      """
    Then the response status is <status>

    Examples:
      | type       | status |
      | text/plain | 415    |
      | text/json  | 200    |

  # No speed requirement is documented: 5 seconds is a proposed limit.
  @TEST_AIQO26-1154 @positive
  Scenario: LP-TC-22 Plate photos are read within 5 seconds
    Given I use the "image AI" API with a valid key
    When I ask the API to read the text on "kansas.png"
    And I ask the API to read the text on "california.jpg"
    And I ask the API to read the text on "newyork.png"
    And I ask the API to read the text on "pennsylvania.png"
    And I ask the API to read the text on "california-border.png"
    And I ask the API to read the text on "pennsylvania-border.png"
    Then every response status is 200
    And every response arrives within 5 seconds
