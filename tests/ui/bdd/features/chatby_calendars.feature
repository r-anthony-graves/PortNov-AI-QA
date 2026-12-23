@chatby_portal
Feature: Calendars

  Background:
    Given I am signed in to the Portal

  @TEST_AIQO26-734 @positive
  Scenario: TC-52 See the starting values of a new calendar
    Given I open the form for a new calendar
    Then the calendar setting "Start" is "09:00"
    And the calendar setting "End" is "17:00"
    And the calendar setting "Events per slot" is "1"
    And the calendar setting "Booking horizon" is "30"

  @TEST_AIQO26-734 @negative
  Scenario Outline: TC-52 Refuse a calendar with "<field>" set to "<value>"
    Given I open the form for a new calendar
    When I try to save the calendar "QA BDD wrong" with "<field>" set to "<value>"
    Then the calendar form shows the error "<error>"
    And the calendar "QA BDD wrong" is not in the list

    Examples:
      | field | value | error                                                     |
      | Name  |       | The Name field is required.                               |
      | Start | 18:00 | Allowed start time must be earlier than allowed end time. |

  @TEST_AIQO26-734 @negative
  Scenario Outline: TC-52 Refuse the number <value> for "<field>"
    Given I open the form for a new calendar
    When I try to save the calendar "QA BDD number" with "<field>" set to "<value>"
    Then the calendar setting "<field>" is refused
    And the calendar "QA BDD number" is not in the list

    Examples:
      | field           | value |
      | Interval        | -1    |
      | Events per slot | 0     |
      | Booking horizon | 0     |

  # ChatBy saves Monday to Friday instead of showing an error.
  @TEST_AIQO26-734 @known_defect
  Scenario: TC-52 Refuse a calendar without any weekday
    Given I open the form for a new calendar
    When I try to save the calendar "QA BDD no weekdays" without any weekday
    Then the calendar "QA BDD no weekdays" is not in the list

  @TEST_AIQO26-734 @known_defect
  Scenario: TC-52 Refuse an appointment that is longer than the working day
    Given I open the form for a new calendar
    When I try to save the calendar "QA BDD too long" with "Duration" set to "600"
    Then the calendar "QA BDD too long" is not in the list

  @TEST_AIQO26-734 @positive
  Scenario: TC-52 Create a calendar and archive it
    Given I have a calendar "QA BDD hours" with 15 minutes between events
    Then I see the message "Calendar created."
    And the calendar has the tabs "Calendar, Events, Add event, Sync, Settings"
    And the calendar "QA BDD hours" is in the list
    When I archive the calendar
    Then I see the message "Calendar archived."
    And the calendar "QA BDD hours" is not in the list

  @TEST_AIQO26-734 @negative
  Scenario: TC-52 Accept only events that follow the calendar rules
    Given I have a calendar "QA BDD rules" with 15 minutes between events
    When I add the event "First" on "Tuesday" at "10:00"
    Then I see the message "Event added."
    And the event "First" takes place from "10:00" to "11:00"
    When I add the event "Weekend" on "Saturday" at "10:00"
    Then I see the message "This calendar does not allow appointments on the selected day."
    When I add the event "Early" on "Tuesday" at "08:00"
    Then I see the message "The requested appointment is outside the allowed calendar hours."
    When I add the event "Late" on "Tuesday" at "16:30"
    Then I see the message "The requested appointment is outside the allowed calendar hours."
    When I add the event "Far" on "a day after the booking horizon" at "10:00"
    Then I see the message "This calendar does not allow bookings more than 30 days in advance."
    When I add the event "Overlap" on "Tuesday" at "10:30"
    Then I see the message "The requested appointment is too close to another event."
    When I add the event "No break" on "Tuesday" at "11:00"
    Then I see the message "The requested appointment is too close to another event."
    And there is no event "No break"

  @TEST_AIQO26-734 @positive
  Scenario: TC-52 Move and cancel an event
    Given I have a calendar "QA BDD events" with 15 minutes between events
    And I add the event "First" on "Tuesday" at "10:00"
    When I add the event "Second" on "Tuesday" at "11:15"
    Then I see the message "Event added."
    When I move the event "Second" to "Tuesday" at "10:30"
    Then I see the message "The requested appointment is too close to another event."
    And the event "Second" takes place from "11:15" to "12:15"
    When I move the event "Second" to "Wednesday" at "09:00"
    Then the event "Second" takes place from "09:00" to "10:00"
    When I cancel the event "First"
    Then the event "First" is not active

  @TEST_AIQO26-734 @negative
  Scenario: TC-52 Refuse an event on a closed day
    Given I have a calendar "QA BDD closed" with 0 minutes between events
    And I close the calendar on "Wednesday"
    When I add the event "Holiday" on "Wednesday" at "10:00"
    Then there is no event "Holiday"

  @TEST_AIQO26-736 @positive
  Scenario: TC-54 Read events in the month view
    Given I have a calendar "QA BDD month" with 0 minutes between events
    And I add the event "Manual A" on "Tuesday" at "10:00" with the note "QA note only"
    When I open the month of "Tuesday"
    Then the month shows the event "10am Manual A"
    And the event window of "Manual A" can only be read and shows "QA note only"

  @TEST_AIQO26-736 @positive
  Scenario: TC-54 Open all events of a busy day
    Given I have a calendar "QA BDD day view" with 0 minutes between events
    And I add 5 events on "Tuesday" from "09:00" on
    When I open the month of "Tuesday"
    And I open the hidden events of the busy day
    Then the calendar shows 5 events of "Tuesday"

  @TEST_AIQO26-736 @known_defect
  Scenario: TC-54 Show the first three events of a busy day
    Given I have a calendar "QA BDD busy" with 0 minutes between events
    And I add 5 events on "Tuesday" from "09:00" on
    When I open the month of "Tuesday"
    Then the busy day shows "+2 more"

  @TEST_AIQO26-736 @positive
  Scenario: TC-54 Move between months
    Given I have a calendar "QA BDD pages" with 0 minutes between events
    When I open the month "abc"
    Then the calendar shows the current month
    When I show the next month
    Then the calendar shows the next month
    When I reload the calendar
    Then the calendar shows the next month
    When I use a phone-sized screen
    Then the page fits the screen width

  @TEST_AIQO26-736 @positive
  Scenario: TC-54 Share a calendar without its notes
    Given I have a calendar "QA BDD share" with 0 minutes between events
    And I add the event "Manual A" on "Tuesday" at "10:00" with the note "QA note only"
    When I open the Sync tab of the calendar
    Then I can share the calendar for "30 days, 60 days, 90 days" and "30 days" is chosen
    And notes are not shared
    And the public name "QA Calendar" is refused
    And the public name "qa_cal!" is refused
    When I share the calendar with a new public name that starts with "qa-bdd-share"
    Then someone who is not signed in reads the event "Manual A" without the note "QA note only"
    And the public link does not work with a wrong or missing key
    And the key of the public link is hidden after a reload
    When I archive the calendar
    Then the public link no longer works

  @TEST_AIQO26-736 @known_defect
  Scenario: TC-54 Give a public link that works outside the server
    Given I have a calendar "QA BDD address" with 0 minutes between events
    When I share the calendar with a new public name that starts with "qa-bdd-address"
    Then the public link starts with the address of the Portal

  @TEST_AIQO26-736 @known_defect
  Scenario: TC-54 Use the public name of an archived calendar again
    Given I have a calendar "QA BDD old" with 0 minutes between events
    When I share the calendar with a new public name that starts with "qa-bdd-reuse"
    And I archive the calendar
    And I have a calendar "QA BDD new" with 0 minutes between events
    And I give the calendar the same public name
    Then I see the message "Public link settings saved."
