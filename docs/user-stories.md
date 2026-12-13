User story: Log interest in recommended albums



As the application owner

I  want to log user interest in recommended albums

So I can improve the recommendations



Scenario 1: User views a recommendation

Given an album has associated recommended albums

When  the user selects a detailed view of a recommended album

Then  the display count in the server database should be updated for the associated albums



Scenario 2: User clicks link to buy recommended album

Given an album has associated recommended albums

&#x20;     and the recommendation has a valid link

When  the user clicks the link to buy the album

Then  the is clicked field in the server database should be updated for the associated albums





