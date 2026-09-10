Sentry issues can be linked to GitHub. However, they are locked behind a paywall.

Running this service allows for free linking of Sentry issues to GitHub issues by using Sentry's Webhooks feature.

<img width="865" height="675" alt="RO8AF" src="https://github.com/user-attachments/assets/4b51ba3d-87cf-44a8-a9b4-8b3e548f9f0f" />

---

## Setup

**First: Setting Up Sentry-To-GitHub Locally**

1. Clone the repository
2. You will need to create a GitHub App and set it up:
  i. Go to GitHub Settings -> Developer Settings -> GitHub Apps
  ii. Create a new GitHub App and enter the details. You do not need a Webhook, but you will require Repository Permissions to Read & Write Issues
3. Once you have the GitHub App, generate a private key and move this into the repository, you can create a directory named `credentials/` or `secrets/` and store it there, those two are added to the .gitignore
4. Copy the `sentrytogithub/.env.example` into `sentrytogithub/.env` and update your environment variables
5. Create a Python virtual environment and install `requirements.txt` (`python3 -m venv ./venv && source venv/scripts/activate && pip3 install -r requirements.txt`)
6. Run it with `python3 sentrytogithub`

It will now listen for POST requests to `<ip:port>/webhook/<webhook_id>`

> [!WARNING]
> Beware that anyone with the URL & webhook ID will be able to POST and create Issues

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
3. In your Sentry organization, go to Settings -> Integrations -> Create New Internal Integration, set the Webhook URL to `<ip:port>/webhook/<webhook_id>` & enable Alert Action
   <img width="1627" height="709" alt="iCO4r" src="https://github.com/user-attachments/assets/dcad37d1-e8e5-4713-b6cf-910d4c9a398b" />

5. Now, just create an Alert and use the "Send a Notification via an Integration" action, and select the Integration you just created
