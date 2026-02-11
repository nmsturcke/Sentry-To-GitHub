# TODO / Ideas

## TODOs
- [x] On app.auth.get_or_create_auth_client validate whether access_token has expired & refresh if necessary
- [x] If this is being made public, add a license file.
- [x] TODOs in code.
- [ ] Update README or add CONTRIBUTING/INSTALL files, especially regarding GitHub App creation as it can be convoluted. 


## Ideas
- Consider sending a message in the issue every time that issue occurs.
  - This would probably require saving issue IDs.
  - Additionally... I think it doesn't make much sense as Sentry provides all that information within the issue link. This tool is more to just allow for linking issues to fixes.
- Close Sentry Issue when GitHub issue is closed (not sure if this is even possible with Sentry's API)
  - This appears to be possible, would need to:
    1. Save the Sentry Issue ID and link it to the GitHub Issue ID.
    2. The user would have to create a Webhook in GitHub that sends a request to the app when an issue is closed.
    3. The app would then have to handle that request and close the corresponding Sentry.
