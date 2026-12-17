# encoding: utf-8
"""Shared helpers: Python 3 standard library only.

Replaces the bundled Alfred-Workflow and requests libraries. Alfred-Workflow
shows notifications through a bundled Intel-only Notify.app, which needs
Rosetta; here notifications go through osascript instead.
"""

import json
import os
import subprocess
import urllib.parse
import urllib.request

# Same keychain service/account Alfred-Workflow used, so existing tokens work.
SERVICE = os.environ.get('alfred_workflow_bundleid',
                         'com.stefanotranquillini.alfred.slackstatus')
ACCOUNT = 'slack_token'

# The setup keywords use {var:setup_keyword}. Blanking it hides them once a
# working token is saved; setting it back shows them again.
SETUP_KEYWORD = 'sssetup'

# Slack errors that mean the token itself is bad and setup is needed again.
AUTH_ERRORS = ('invalid_auth', 'not_authed', 'token_revoked',
               'token_expired', 'account_inactive')


def notify(title, text=''):
    # Pass values as argv so no AppleScript escaping is needed.
    script = ('on run argv\n'
              'display notification (item 2 of argv) with title (item 1 of argv)\n'
              'end run')
    subprocess.run(['osascript', '-e', script, title, text[:250]],
                   capture_output=True)


def set_setup_keyword(visible):
    """Show (sssetup) or hide (blank) the setup keywords. Only under Alfred."""
    bundleid = os.environ.get('alfred_workflow_bundleid')
    if not bundleid:
        return
    script = ('on run argv\n'
              'tell application id "com.runningwithcrayons.Alfred" to '
              'set configuration "setup_keyword" to value (item 1 of argv) '
              'in workflow (item 2 of argv) with exportable\n'
              'end run')
    subprocess.run(['osascript', '-e', script,
                    SETUP_KEYWORD if visible else '', bundleid],
                   capture_output=True)


def get_password():
    res = subprocess.run(['security', 'find-generic-password', '-s', SERVICE,
                          '-a', ACCOUNT, '-w'], capture_output=True, text=True)
    return res.stdout.strip() if res.returncode == 0 else None


def save_password(token):
    subprocess.run(['security', 'add-generic-password', '-U', '-s', SERVICE,
                    '-a', ACCOUNT, '-w', token], check=True, capture_output=True)


def delete_password():
    subprocess.run(['security', 'delete-generic-password', '-s', SERVICE,
                    '-a', ACCOUNT], capture_output=True)


def slack(method, token, json_body=None, params=None, http_method='POST'):
    """Call a Slack Web API method. Returns (parsed JSON, raw body)."""
    url = 'https://slack.com/api/' + method
    if params:
        url += '?' + urllib.parse.urlencode(params)
    headers = {'Authorization': 'Bearer ' + token}
    data = None
    if json_body is not None:
        data = json.dumps(json_body).encode('utf-8')
        headers['Content-Type'] = 'application/json; charset=utf-8'
    req = urllib.request.Request(url, data=data, headers=headers,
                                 method=http_method)
    with urllib.request.urlopen(req, timeout=15) as resp:
        body = resp.read().decode('utf-8')
    return json.loads(body), body


def variables(arg=None, **vars):
    """Alfred JSON output, matching Alfred-Workflow's Variables()."""
    o = {'variables': {k: str(v) for k, v in vars.items()}}
    if arg is not None:
        o['arg'] = arg
    return json.dumps({'alfredworkflow': o})
