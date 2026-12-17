This workflow allows you to set your slack status via Alfred.

It has pre-defined set of statuses, but by modifying the workflow you can add yours.

# Setup
Since Slack has changed auth flow, you have to add this app to your Slack and perform an Oauth Login 

<a href="https://slack.com/oauth/v2/authorize?client_id=3091729876.2525836761175&scope=&user_scope=users.profile:write,dnd:write,users:write"><img alt="Add to Slack" height="40" width="139" src="https://platform.slack-edge.com/img/add_to_slack.png" srcSet="https://platform.slack-edge.com/img/add_to_slack.png 1x, https://platform.slack-edge.com/img/add_to_slack@2x.png 2x" /></a>

Then in Alfred do the following:

- `sssetup` and init the Oauth operation, the slack webpage will open and you will be prompted with Oauth
- A redirect to a page will show you your token, it's `xoxp-..`
- Copy the token
- run `sssetup` but select "paste token" and add the token as parameter of that action
- the token is checked with Slack before it is saved, and a notification shows the result:
  "Token saved" with the user and workspace it belongs to, or "Token not saved" with Slack's error
- once a working token is saved, the `sssetup` keywords hide themselves. They come back
  automatically if Slack later rejects the token (or there is none), and you can bring
  them back yourself by setting the workflow's `setup_keyword` environment variable to
  `sssetup` in Alfred Preferences
- while visible, run the "paste token" action with no token to check the saved token,
  or with `--clear` to remove it

## Upgrading from an earlier version
Your existing token is kept: it stays in the same keychain entry, so there is no need to
paste it again. After installing, `sssetup` is visible until the token has been checked once.
Run `sssetup`, select "paste token" and press enter without a token: the saved token is
checked with Slack, a "Token OK" notification is shown and the setup keywords hide themselves.

## Exporting the workflow
Hiding the setup keywords stores an empty `setup_keyword` in the workflow, so a copy exported
after setup starts with them hidden. They come back the first time a status is set without a
working token, or you can set `setup_keyword` to `sssetup` before exporting.

# Usage:


![Usage screenshot](doc/commands.png)


List of commands:

- `ssbrb`: Be Right Back: asks for DND and to Close Slack
- `ssfocus`: Focusing: asks for DND and to Close Slack
- `ssmeeting`: In a Meeting: asks for DND and to Close Slack
- `ssdnd`: Do Not Disturb: always sets DND, asks to Close Slack
- `ssafk`: Away from Keyboard
- `sslunch`: Lunch
- `ssback`: Resets the status and DND (and reopens Slack)


Result (of lunch command):

![Usage screenshot](doc/status.png)

## Details
The statuses ask (via filter list) for DND: this means that the snooze is set to false aka you don't get notifications.

Some of them also asks if you want to close Slack app. If so it will be reopened as soon as the status expires.

e.g. `ssbrb` > `yes` > `yes` : will set the BRB, set the snooze and close the Slack app. After 10 minutes (that's the default for that status) the status and snooze will be reset. The slack App will be opened automatically.

In fact, each status has a default duration, but you can also specify your duration by inputing the number in minutes, e.g. `ssbrb 15` will set BRB for 15 minutes.

**NOTE: if you specify `0` it will not be reset and slack will not automatically be reopened. Slack statuses expire at 00:00.**


#Editing existing statuses or adding others. 

All status settings are in the Arg&Vars object that follows each command, the fields are:

- `default`: the default minutes that applies to that status
- `dnd`: set `--dnd` if you want the dnd (usually this is asked in the second step, but you can skip that and force the dnd)
- `close`: set `--close` if you want to close the App(usually this is asked in the second step, but you can skip that and force the app to be closed)
- `icons`: the icon for the status
- `text`: the text for the status
- `minutes`: `{query}` : this is needed to pass the minutes to the script

You can modify existing or creating a new one.

You can connect directly this Args&Vars to `Main Script` if all the fields are set.

There's a python script that handles the update of the statuses.

# Requirements
The scripts run on the macOS system Python 3 (`/usr/bin/python3`, installed with the
Xcode Command Line Tools: `xcode-select --install`) and use only the standard library,
so they run natively on Apple Silicon without Rosetta. Notifications are shown via
`osascript` and the Slack token is stored in the login keychain.
