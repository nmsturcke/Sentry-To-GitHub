Sentry issues can be linked to GitHub. However, they are locked behind a paywall.

Running this service allows for free linking of Sentry issues to GitHub issues by using Sentry's Webhooks feature.

<img width="865" height="675" alt="RO8AF" src="https://github.com/user-attachments/assets/4b51ba3d-87cf-44a8-a9b4-8b3e548f9f0f" />

---

## Setup

You will need Python (the CI uses Python 3.13) & a running MongoDB instance, either locally or hosted elsewhere. Run the commands below from the repository's root directory.

**First: Setting Up Sentry-To-GitHub Locally**

1. Clone the repository
2. You will need to create a GitHub App and set it up:
   - Go to GitHub Settings -> Developer Settings -> GitHub Apps
   - Create a new GitHub App and enter the details. You do not need a Webhook, but you will require Repository Permissions to Read & Write Issues
   - Once created, go to Install App and install it on the account or organization that owns your repository. Make sure it has access to the repository where you want the issues to be created, and that Issues are enabled there
3. Once you have the GitHub App, generate a private key and move this into the repository, you can create a directory named `credentials/` or `secrets/` and store it there, those two are added to the .gitignore
   - Relative paths in `GITHUB_PRIVATE_KEY_PATH` start inside `sentrytogithub/`. For example, `credentials/github-app.pem` points to `sentrytogithub/credentials/github-app.pem`. You can also use an absolute path
4. Copy the `sentrytogithub/.env.example` into `sentrytogithub/.env` and update your environment variables
   - Set `DATABASE_URI` to your MongoDB connection URI & `DATABASE_NAME` to the database you want to use (the default is `sentrytogithub`)
   - Copy your GitHub App's Client ID into `GITHUB_CLIENT_ID`, generate a client secret for `GITHUB_CLIENT_SECRET`, and set `GITHUB_PRIVATE_KEY_PATH` to the private key you downloaded. The current code requires the client secret to be set, although it only uses the Client ID & private key to authenticate
5. Create a Python virtual environment and install `requirements.txt` (`python3 -m venv ./venv && source venv/bin/activate && pip3 install -r requirements.txt`)
   - The command above is for Linux/macOS. On Windows PowerShell, run:

     ```powershell
     py -3.13 -m venv ./venv
     .\venv\Scripts\Activate.ps1
     python -m pip install -r requirements.txt
     ```

6. Run it with `python3 sentrytogithub`
   - On Windows, use `python sentrytogithub` after activating the virtual environment

It will now listen for POST requests to `<ip:port>/webhook/<webhook_id>`

By default, it listens on `localhost:5000`. Sentry needs to be able to reach it, so you will need a public HTTPS URL, for example `https://your-domain.com/webhook/<webhook_id>`. A localhost URL will not work for Sentry.

If you are deploying it, you can run `hypercorn sentrytogithub.asgi:app --bind 127.0.0.1:5000` behind an HTTPS reverse proxy. Keep `QUART_DEBUG=False` & use `ENVIRONMENT=production`, as development mode saves incoming events into `sentrytogithub/saved_events/`.

> [!WARNING]
> Beware that anyone with the URL & webhook ID will be able to POST and create Issues
>
> Use a long, randomly generated webhook ID & keep it private, including in screenshots or logs. You can generate one with `python -c "import secrets; print(secrets.token_urlsafe(32))"`

**Second: Setting Up the Sentry Integration**

> [!NOTE]
> Currently, the only way of creating a webhook is to manually create it in the database. In my mind there is a frontend similar to [Sentry to Discord](https://sentrydiscord.dev/) which has been an inspiration for this project, but I have still not got round to creating that.
> 
> <img width="396" height="137" alt="8PzmF" src="https://github.com/user-attachments/assets/66f1cbac-825d-4581-a0c4-9a3c749a7f3b" />

1. Create a new Webhook. As it says in the note above, currently you just have to manually insert a document into the database.
   - `webhook_id`: The ID of the webhook, this determines the URL path
   - `repository`: The repository where you want the issues to be created
   - `assignees`: List of GitHub users you want to automatically be assigned on each new Issue
   - `labels`: List of labels you want to automatically be assigned on each new issue

   Insert this into the `webhooks` collection in the database you set in `DATABASE_NAME`. For example, you can use MongoDB Compass to insert a document like this, replacing the webhook ID & repository with your own:

   ```json
   {
     "webhook_id": "REPLACE_WITH_YOUR_GENERATED_ID",
     "repository": "owner/repository",
     "assignees": [],
     "labels": []
   }
   ```

   Use `owner/repository` for the repository, and lists of strings for assignees & labels, for example `["your-github-username"]` or `["bug"]`. You can leave these lists empty. The service also adds the `sentry-to-github` label to each issue.

2. In your Sentry organization, go to Settings -> Integrations -> Create New Internal Integration, set the Webhook URL to `<ip:port>/webhook/<webhook_id>` & enable Alert Action
   - Use the full public HTTPS URL mentioned above

   <img width="1627" height="709" alt="iCO4r" src="https://github.com/user-attachments/assets/dcad37d1-e8e5-4713-b6cf-910d4c9a398b" />

3. Now, just create an Alert and use the "Send a Notification via an Integration" action, and select the Integration you just created
   - This should be an Issue Alert. Trigger an event that matches your alert to check that an issue is created in GitHub

> [!NOTE]
> Each webhook delivery creates a new GitHub issue, so repeated alerts can create duplicates. Closing the issue in GitHub will not close it in Sentry.
