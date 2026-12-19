*** Settings ***
Library           Browser
Library           Process
Suite Setup       Start Web Application
Suite Teardown    Stop Web Application
Test Setup        Open Game
Test Teardown     Close Browser

*** Variables ***
${BASE_URL}       http://127.0.0.1:5000
${HEADLESS}       ${True}

*** Test Cases ***
Player Game Reports Ties And Updates The Score
    Click    button[name="mode"][value="pvp"]
    Get Text    h2#game-title    ==    Kaksi pelaajaa
    Select Options By    select[name="first_move"]    value    k
    Select Options By    select[name="second_move"]    value    k
    Click    form.move-form button[type="submit"]
    Get Text    .round-result h3    ==    Tasapeli!
    Get Text    .ties strong    ==    1

    Select Options By    select[name="first_move"]    value    p
    Select Options By    select[name="second_move"]    value    k
    Click    form.move-form button[type="submit"]
    Get Text    .round-result h3    ==    Pelaaja 1 voitti!
    Get Text    .scoreboard .score:first-child strong    ==    1
    Get Text    .scoreboard .score:nth-of-type(3) strong    ==    0

Basic AI Plays A Move And Reports The Round
    Click    button[name="mode"][value="ai"]
    Select Options By    select[name="first_move"]    value    k
    Click    form.move-form button[type="submit"]
    Get Text    .round-result h3    ==    Tietokone voitti!
    ${round}=    Get Text    .round-result p
    Should Contain    ${round}    Tietokone valitsi: Paperi
    Get Text    .scoreboard .score:nth-of-type(3) strong    ==    1

AI Game Continues At Three-Two And Ends At Four-Two
    Click    button[name="mode"][value="ai"]
    FOR    ${move}    IN    k    p    p    s    k
        Select Options By    select[name="first_move"]    value    ${move}
        Click    form.move-form button[type="submit"]
    END
    Get Text    .scoreboard .score:first-child strong    ==    3
    Get Text    .scoreboard .score:nth-of-type(3) strong    ==    2
    Get Element Count    form.move-form    ==    1

    Select Options By    select[name="first_move"]    value    p
    Click    form.move-form button[type="submit"]
    Get Text    .round-result h3    ==    Peli päättyi!
    Get Text    .final-result    ==    Sinä voitit! Ottelu päättyi, kun voittajalla oli vähintään 3 voittoa ja 2 voittoa enemmän kuin vastustajalla.
    Get Text    .scoreboard .score:first-child strong    ==    4
    Get Text    .scoreboard .score:nth-of-type(3) strong    ==    2
    Get Element Count    form.move-form    ==    0

Player Game Ends At Three-One
    Click    button[name="mode"][value="pvp"]
    FOR    ${index}    IN RANGE    2
        Select Options By    select[name="first_move"]    value    p
        Select Options By    select[name="second_move"]    value    k
        Click    form.move-form button[type="submit"]
    END
    Select Options By    select[name="first_move"]    value    s
    Select Options By    select[name="second_move"]    value    s
    Click    form.move-form button[type="submit"]
    Select Options By    select[name="first_move"]    value    k
    Select Options By    select[name="second_move"]    value    p
    Click    form.move-form button[type="submit"]
    Get Element Count    form.move-form    ==    1
    Select Options By    select[name="first_move"]    value    p
    Select Options By    select[name="second_move"]    value    k
    Click    form.move-form button[type="submit"]
    Get Text    .round-result h3    ==    Peli päättyi!
    Get Text    .final-result    ==    Pelaaja 1 voitti! Ottelu päättyi, kun voittajalla oli vähintään 3 voittoa ja 2 voittoa enemmän kuin vastustajalla.
    Get Text    .scoreboard .score:first-child strong    ==    3
    Get Text    .scoreboard .score:nth-of-type(3) strong    ==    1
    Get Element Count    form.move-form    ==    0

Improved AI Retains Its Move History Between Rounds
    Click    button[name="mode"][value="improved"]
    FOR    ${index}    IN RANGE    3
        Select Options By    select[name="first_move"]    value    p
        Click    form.move-form button[type="submit"]
    END
    ${result_text}=    Get Text    .round-result p
    Should Contain    ${result_text}    Tietokone valitsi: Sakset

Browser Sessions Keep Separate Game State
    Click    button[name="mode"][value="pvp"]
    Select Options By    select[name="first_move"]    value    k
    Select Options By    select[name="second_move"]    value    s
    Click    form.move-form button[type="submit"]
    Get Text    .scoreboard .score:first-child strong    ==    1

    New Context
    New Page    ${BASE_URL}
    Get Text    h2#mode-title    ==    Valitse pelimuoto
    Get Element Count    .scoreboard    ==    0

Reset Returns To Mode Selection
    Click    button[name="mode"][value="ai"]
    Select Options By    select[name="first_move"]    value    k
    Click    form.move-form button[type="submit"]
    Click    .game-heading button[type="submit"]
    Get Text    h2#mode-title    ==    Valitse pelimuoto
    Get Element Count    .scoreboard    ==    0

*** Keywords ***
Start Web Application
    ${process}=    Start Process    python    src/web_app.py    stdout=/dev/null    stderr=/dev/null
    Set Suite Variable    ${WEB_PROCESS}    ${process}
    Wait Until Keyword Succeeds    30 sec    1 sec    Web Server Is Ready

Web Server Is Ready
    ${status}=    Evaluate    urllib.request.urlopen("${BASE_URL}", timeout=1).status    modules=urllib.request
    Should Be Equal As Integers    ${status}    200

Stop Web Application
    Terminate Process    ${WEB_PROCESS}

Open Game
    New Browser    chromium    headless=${HEADLESS}
    New Context
    New Page    ${BASE_URL}
