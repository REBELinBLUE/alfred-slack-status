# encoding: utf-8
"""Save, check or clear the Slack token.

Prints an Alfred JSON object whose variables SETUP_TITLE and SETUP_TEXT are
shown by a Post Notification output in the workflow, so the result of every
action is always visible.
"""

import argparse
import sys

from slack_common import save_password, delete_password, get_password, \
    slack, variables, set_setup_keyword


def check(token):
    """Return (ok, message) after asking Slack who the token belongs to."""
    try:
        res, _ = slack('auth.test', token)
    except Exception as e:  # network / HTTP errors
        return False, 'Could not reach Slack: %s' % e
    if not res.get('ok'):
        return False, 'Slack rejected the token: %s' % res.get('error', 'unknown error')
    return True, 'Signed in as %s on %s' % (res.get('user', '?'), res.get('team', '?'))


def main(argv):
    parser = argparse.ArgumentParser()
    parser.add_argument('token', nargs='?')
    parser.add_argument('--clear', dest='clear', default=False,
                        action='store_true')
    parser.add_argument('--check', dest='check', default=False,
                        action='store_true')
    parser.add_argument('--echo', dest='echo', default=False,
                        action='store_true')
    args = parser.parse_args(argv)

    if args.clear:
        delete_password()
        set_setup_keyword(True)
        title, text, failed = 'Token deleted', 'The Slack token was removed', 0
    elif args.echo:
        print(get_password() or '', file=sys.stderr)
        return 0
    elif args.token and not args.token.startswith('-'):
        token = args.token.strip()
        ok, msg = check(token)
        if ok:
            save_password(token)
            set_setup_keyword(False)
            title, text, failed = 'Token saved', msg + ' (sssetup is now hidden)', 0
        else:
            title, text, failed = 'Token not saved', msg, 1
    else:
        # no argument (or --check): verify the token that is already saved
        token = get_password()
        if not token:
            title, text, failed = 'No token saved', \
                'Run the setup again and paste your xoxp- token', 1
        else:
            ok, msg = check(token)
            if ok:
                set_setup_keyword(False)
            title, text, failed = ('Token OK' if ok else 'Token not working'), msg, int(not ok)

    print(variables(text, SETUP_TITLE=title, SETUP_TEXT=text, FAILED=failed))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
