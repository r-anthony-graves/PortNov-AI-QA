@image_ai
Feature: Image and speech AI API
  Each scenario covers one Jira test case. The @TEST_ tag is its Jira number.

  @TEST_AIQO26-1114 @positive
  Scenario: AI-TC-01 Detect labels recognizes a license plate
    Given I use the "image AI" API with a valid key
    And I have the photo "kansas.png"
    When I send POST "/api/Image/detect-labels" with the body:
      """
      {"base64Image": "{{photo:kansas.png}}", "maxLabels": 5, "minConfidence": 70}
      """
    Then the response status is 200
    And one item has "name" equal to "License Plate"
    And the response list has at most 5 items
    And every item has "confidence" from 70 to 100

  @TEST_AIQO26-1115 @positive
  Scenario: AI-TC-02 Detect labels works without the optional limits
    Given I use the "image AI" API with a valid key
    And I have the photo "kansas.png"
    When I send POST "/api/Image/detect-labels" with the body:
      """
      {"base64Image": "{{photo:kansas.png}}"}
      """
    Then the response status is 200
    And one item has "name" equal to "License Plate"

  @TEST_AIQO26-1116 @negative @known_defect
  Scenario: AI-TC-03 Detect labels rejects a confidence above 100
    Given I use the "image AI" API with a valid key
    And I have the photo "kansas.png"
    When I send POST "/api/Image/detect-labels" with the body:
      """
      {"base64Image": "{{photo:kansas.png}}", "minConfidence": 101}
      """
    Then the response status is 400
    And the response text contains "minConfidence"

  @TEST_AIQO26-1117 @negative
  Scenario: AI-TC-04 Analyze faces returns no face for a photo without people
    Given I use the "image AI" API with a valid key
    And I have the photo "kansas.png"
    When I send POST "/api/Image/analyze-faces" with the body:
      """
      {"base64Image": "{{photo:kansas.png}}"}
      """
    Then the response status is 200
    And the response list has 0 items

  @TEST_AIQO26-1118 @positive
  Scenario: AI-TC-05 Analyze faces finds one face
    Given I use the "image AI" API with a valid key
    And I have the photo "person.jpg"
    When I send POST "/api/Image/analyze-faces" with the body:
      """
      {"base64Image": "{{photo:person.jpg}}"}
      """
    Then the response status is 200
    And the response list has 1 items

  @TEST_AIQO26-1119 @positive
  Scenario: AI-TC-06 Compare faces matches the same person
    Given I use the "image AI" API with a valid key
    And I have the photo "person.jpg"
    When I send POST "/api/Image/compare-faces" with the body:
      """
      {"sourceBase64Image": "{{photo:person.jpg}}", "targetBase64Image": "{{photo:person.jpg}}", "similarityThreshold": 90}
      """
    Then the response status is 200
    And the response list has 1 items
    And every item has "similarity" from 90 to 100

  @TEST_AIQO26-1120 @negative
  Scenario: AI-TC-07 Compare faces does not match different people
    Given I use the "image AI" API with a valid key
    And I have the photo "person.jpg"
    And I have the photo "other-person.jpg"
    When I send POST "/api/Image/compare-faces" with the body:
      """
      {"sourceBase64Image": "{{photo:person.jpg}}", "targetBase64Image": "{{photo:other-person.jpg}}", "similarityThreshold": 90}
      """
    Then the response status is 200
    And the response list has 0 items

  @TEST_AIQO26-1121 @negative @known_defect
  Scenario: AI-TC-08 Compare faces handles photos without faces
    Given I use the "image AI" API with a valid key
    And I have the photo "kansas.png"
    When I send POST "/api/Image/compare-faces" with the body:
      """
      {"sourceBase64Image": "{{photo:kansas.png}}", "targetBase64Image": "{{photo:kansas.png}}", "similarityThreshold": 90}
      """
    Then the response status is 400

  @TEST_AIQO26-1122 @positive
  Scenario: AI-TC-09 Text to speech returns audio
    Given I use the "image AI" API with a valid key
    When I send POST "/api/Speech/convert-text-to-speech?voice=Joanna" with the body:
      """
      {"text": "The weather is sunny today"}
      """
    Then the response status is 200
    And the response contains audio

  @TEST_AIQO26-1123 @positive
  Scenario: AI-TC-10 Text to speech uses the default voice
    Given I use the "image AI" API with a valid key
    When I send POST "/api/Speech/convert-text-to-speech" with the body:
      """
      {"text": "Hello"}
      """
    Then the response status is 200
    And the response contains audio

  @TEST_AIQO26-1124 @negative @known_defect
  Scenario: AI-TC-11 Text to speech rejects an unknown voice
    Given I use the "image AI" API with a valid key
    When I send POST "/api/Speech/convert-text-to-speech?voice=NoSuchVoice" with the body:
      """
      {"text": "Hello"}
      """
    Then the response status is 400
    And the response text contains "voice"

  # The API definition does not say how empty text is handled, so 400 is still to be confirmed.
  @TEST_AIQO26-1125 @negative @to_confirm
  Scenario: AI-TC-12 Text to speech handles empty text
    Given I use the "image AI" API with a valid key
    When I send POST "/api/Speech/convert-text-to-speech?voice=Joanna" with the body:
      """
      {"text": ""}
      """
    Then the response status is 400

  @TEST_AIQO26-1126 @positive
  Scenario: AI-TC-13 Speech to text returns the spoken words
    Given I use the "image AI" API with a valid key
    When I send POST "/api/Speech/convert-text-to-speech?voice=Joanna" with the body:
      """
      {"text": "The weather is sunny today"}
      """
    Then the response contains audio
    When I send the returned audio to be turned into text
    Then the response status is 200
    And the response text contains the words "weather, sunny, today"

  @TEST_AIQO26-1127 @negative @known_defect
  Scenario: AI-TC-14 Speech to text rejects a file that is not audio
    Given I use the "image AI" API with a valid key
    When I send a sound file that only contains the text "not audio"
    Then the response status is 400

  @TEST_AIQO26-1128 @negative
  Scenario Outline: AI-TC-15 Missing required data is rejected by <endpoint>
    Given I use the "image AI" API with a valid key
    When I send POST "/api/<endpoint>" with the body:
      """
      {}
      """
    Then the response status is 400

    Examples:
      | endpoint                      |
      | Image/detect-labels           |
      | Image/analyze-faces           |
      | Image/compare-faces           |
      | Speech/convert-text-to-speech |

  @TEST_AIQO26-1128 @negative
  Scenario: AI-TC-15 Missing sound file is rejected by speech to text
    Given I use the "image AI" API with a valid key
    When I send the speech form without a sound file
    Then the response status is 400

  @TEST_AIQO26-1129 @negative @known_defect
  Scenario Outline: AI-TC-16 Invalid base64 photo is rejected by <endpoint>
    Given I use the "image AI" API with a valid key
    When I send POST "/api/Image/<endpoint>" with the body:
      """
      {<photos>}
      """
    Then the response status is 400

    Examples:
      | endpoint      | photos                                                                                             |
      | detect-labels | "base64Image": "not-base64!"                                                                       |
      | analyze-faces | "base64Image": "not-base64!"                                                                       |
      | compare-faces | "sourceBase64Image": "not-base64!", "targetBase64Image": "not-base64!", "similarityThreshold": 90 |

  @TEST_AIQO26-1130 @negative
  Scenario Outline: AI-TC-17 <endpoint> without an API key is rejected
    Given I use the "image AI" API without a key
    When I send POST "/api/<endpoint>" with the body:
      """
      {}
      """
    Then the response status is 401
    And the response text contains "API Key was not provided."

    Examples:
      | endpoint                      |
      | Image/detect-labels           |
      | Image/analyze-faces           |
      | Image/compare-faces           |
      | Speech/convert-text-to-speech |
      | Speech/convert-speech-to-text |

  @TEST_AIQO26-1131 @negative
  Scenario Outline: AI-TC-18 <endpoint> with an invalid API key is rejected
    Given I use the "image AI" API with the key "invalid-key-123"
    When I send POST "/api/<endpoint>" with the body:
      """
      {}
      """
    Then the response status is 401
    And the response text contains "Unauthorized client."

    Examples:
      | endpoint                      |
      | Image/detect-labels           |
      | Image/analyze-faces           |
      | Image/compare-faces           |
      | Speech/convert-text-to-speech |
      | Speech/convert-speech-to-text |

  @TEST_AIQO26-1132 @positive
  Scenario: AI-TC-19 Cookie get and check work together
    Given I use the "image AI" API without a key
    When I send GET "/api/Cookie/check"
    Then the response status is 400
    And the response text contains "Not cookie provided"
    When I send GET "/api/Cookie/get"
    Then the response status is 200
    When I send GET "/api/Cookie/check"
    Then the response status is 200
    And the response text contains "Cookie is valid"
