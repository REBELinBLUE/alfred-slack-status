# encoding: utf-8
"""Print the URL to open to get a Slack user token.

With the workflow's `slack_app_id` configuration set (your own Slack app),
this is the app's "OAuth & Permissions" page, where you install the app to
your workspace and copy the User OAuth Token.

Without it, this is the original author's Slack app, whose redirect page
shows the token after you authorise it.
"""

import os
import random
import re
import string

app_id = os.environ.get('slack_app_id', '').strip()

if re.fullmatch(r'A[A-Z0-9]+', app_id):
    print('https://api.slack.com/apps/%s/oauth' % app_id)
else:
    client_id = '3091729876.2525836761175'
    scopes = 'user_scope=dnd:write,users.profile:write,users:write'
    state = ''.join(random.choices(string.ascii_uppercase + string.digits, k=15))
    print('https://slack.com/oauth/v2/authorize?client_id=' + client_id +
          '&scope=&' + scopes + '&state=' + state)
