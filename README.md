This workflow allows you to set your Slack status via Alfred.

It has a pre-defined set of statuses, but by modifying the workflow you can add your own.

# Requirements
- Alfred with the Powerpack. The self-hiding setup keywords have been tested on Alfred 6.0.6.
- The macOS system Python 3 (`/usr/bin/python3`), installed with the Xcode Command Line
  Tools: `xcode-select --install`. The scripts use only the standard library, so they run
  natively on Apple Silicon without Rosetta.

The Slack token is stored in the login keychain.

# Installation
Zip the repository contents (not the folder itself) and give the file a `.alfredworkflow`
extension, then open it:

```sh
zip -r slack-status.alfredworkflow . -x '.git/*' 'doc/*'
open slack-status.alfredworkflow
```

# Setup
Since Slack has changed its auth flow, you have to add this app to your Slack and perform an OAuth login

<a href="https://slack.com/oauth/v2/authorize?client_id=3091729876.2525836761175&scope=&user_scope=users.profile:write,dnd:write,users:write"><img alt="Add to Slack" height="40" width="139" src="https://platform.slack-edge.com/img/add_to_slack.png" srcSet="https://platform.slack-edge.com/img/add_to_slack.png 1x, https://platform.slack-edge.com/img/add_to_slack@2x.png 2x" /></a>

Then in Alfred do the following:

- run `sssetup` and start the OAuth process: the Slack webpage will open and ask you to authorise the app
- you are redirected to a page that shows your token, it starts with `xoxp-`
- copy the token
- run `sssetup` again, select "paste token" and add the token as the argument of that action
- the token is checked with Slack before it is saved, and a notification shows the result:
  "Token saved" with the user and workspace it belongs to, or "Token not saved" with Slack's error
- once a working token is saved, the `sssetup` keywords hide themselves. They come back
  automatically if Slack later rejects the token (or there is none), and you can bring
  them back yourself by setting the workflow's `setup_keyword` environment variable to
  `sssetup` in Alfred Preferences
- while visible, run the "paste token" action with no token to check the saved token,
  or with `--clear` to remove it

## Using your own Slack app
By default `sssetup` uses the original author's Slack app, and the page that shows your token
after authorising is run by that author. You can create your own Slack app instead, so the
token comes straight from Slack. This is also the way to go if your workspace only allows
approved apps: an admin can approve yours.

1. Go to <https://api.slack.com/apps>, click **Create New App** and choose **From a manifest**.
2. Pick your workspace, then paste the contents of [`slack-app-manifest.json`](slack-app-manifest.json)
   (switch the editor to JSON) and click **Create**. The manifest asks only for the user scopes
   the workflow needs: `users.profile:write` (status), `dnd:write` (Do Not Disturb) and
   `users:write` (presence), and keeps token rotation off so the token does not expire.
3. On the app's **Basic Information** page, copy the **App ID** (it starts with `A`).
4. In Alfred Preferences, right-click the Slack Status workflow, choose **Configure Workflow…**
   and paste the App ID into **Your Slack app ID**.
5. Run `sssetup` and start the OAuth process. With the App ID set, this opens your app's
   **OAuth & Permissions** page. Click **Install to Workspace** (or **Reinstall**), allow the
   permissions, and copy the **User OAuth Token** (`xoxp-…`). If your workspace needs admin
   approval, request it and come back here once the app is approved.
6. Run `sssetup` again, select "paste token" and paste the token, as above.

You only need to do this once: the token does not expire unless you uninstall the app, change
its scopes or turn on token rotation.

## Upgrading from an earlier version
If you replace an earlier version of this workflow (same bundle ID), your existing token is
kept: it stays in the same keychain entry, so there is no need to paste it again. The token is
stored under the workflow's bundle ID, so a copy installed with a different bundle ID needs the
token set up again.

After installing, `sssetup` is visible until the token has been checked once. Run `sssetup`,
select "paste token" and press enter without a token: the saved token is checked with Slack,
a "Token OK" notification is shown and the setup keywords hide themselves.

## Exporting the workflow
Hiding the setup keywords stores an empty `setup_keyword` in the workflow, so a copy exported
after setup starts with them hidden. They come back the first time a status is set without a
working token, or you can set `setup_keyword` to `sssetup` before exporting.

# Usage

![Usage screenshot](doc/commands.png)

_Screenshots are from the original version of the workflow; the keywords below are current._

List of commands:

- `ssbrb`: Be Right Back: asks whether to turn on Do Not Disturb and whether to close Slack
- `ssfocus`: Focusing: asks whether to turn on Do Not Disturb and whether to close Slack
- `ssmeeting`: In a Meeting: asks whether to turn on Do Not Disturb and whether to close Slack
- `ssdnd`: Do Not Disturb: always turns on Do Not Disturb, asks whether to close Slack
- `ssafk`: Away from Keyboard: sets the status straight away
- `sslunch`: Lunch: sets the status straight away
- `ssback`: clears the status, ends any Do Not Disturb snooze, sets your presence back to
  automatic and reopens Slack

Result (of the lunch command):

![Usage screenshot](doc/status.png)

## Details
Turning on Do Not Disturb snoozes Slack notifications for the same number of minutes as the status.

Closing Slack quits the app and reopens it when the status expires, with a notification when it
is closed and when it is reopened.

e.g. `ssbrb` > `yes` > `yes`: sets the BRB status, snoozes notifications and quits Slack. After
10 minutes (the default for that status) the status expires, the snooze ends and Slack is reopened.

Each status has a default duration, but you can give your own in minutes, e.g. `ssbrb 15` sets
BRB for 15 minutes.

**NOTE: with `0` minutes the status has no expiry, so it stays until you change it or run `ssback`.
Do Not Disturb, if chosen, snoozes notifications until midnight, and if you close Slack it is not
reopened automatically.**

# Editing existing statuses or adding others

All status settings are in the Arg and Vars object that follows each command. The fields are:

- `default`: the default minutes for that status
- `dnd`: set `--dnd` to always turn on Do Not Disturb (usually this is asked in the second step,
  but you can skip that question and force it)
- `close`: set `--close` to always close Slack (usually this is asked after the Do Not Disturb
  question, but you can skip that and force the app to be closed)
- `icon`: the emoji for the status, e.g. `:fries:`
- `text`: the text for the status
- `minutes`: `{query}`: this is needed to pass the minutes to the script

You can modify existing statuses or create new ones.

If all the fields are set, you can connect an Arg and Vars object directly to the
`slack_status.py` Run Script object.

# How it works
`slack_status.py` updates the status through the Slack Web API, and `slack_setup.py` checks and
stores the token. Setup results and the close/reopen messages are shown as Alfred notifications;
errors when setting a status are shown with `osascript`.
