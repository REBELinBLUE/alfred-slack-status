# encoding: utf-8

import argparse
import calendar
import datetime
import os
import sys

from slack_common import notify, get_password, slack, variables, \
    set_setup_keyword, AUTH_ERRORS


def convert_minutes_to_epoch(mins):
    future = datetime.datetime.now(datetime.timezone.utc) + \
        datetime.timedelta(minutes=mins + 1)
    return calendar.timegm(future.timetuple())


def minutes_until_midnight():
    now = datetime.datetime.now()
    midnight = (now + datetime.timedelta(days=1)).replace(
        hour=0, minute=0, second=0, microsecond=0)
    return max(1, int((midnight - now).total_seconds() // 60))


def fail(title, text, auth_error=False):
    if auth_error:
        # the token is missing or no longer works: bring setup back
        set_setup_keyword(True)
        text = 'Use sssetup to set your Slack token. ' + text
    notify(title, text)
    print(variables('arg', FAILED=1))
    return 1


def main(argv):
    parser = argparse.ArgumentParser()
    parser.add_argument('text')
    parser.add_argument('icon')
    parser.add_argument('minutes', type=int, nargs='?', const=0,
                        default=os.environ.get('default', '0'))
    parser.add_argument('--dnd', dest='dnd', default=False,
                        action='store_true')
    parser.add_argument('--close', dest='close', default=False,
                        action='store_true')
    parser.add_argument('--reset', dest='reset', default=False,
                        action='store_true')
    args = parser.parse_args(argv)

    data = {'profile': {'status_text': args.text, 'status_emoji': args.icon}}
    # if 0 we go indefinitely
    if args.minutes:
        data['profile']['status_expiration'] = \
            convert_minutes_to_epoch(args.minutes)

    token = get_password()
    if not token:
        return fail('No Slack token set.', '', auth_error=True)

    out = None
    try:
        res, body = slack('users.profile.set', token, json_body=data)
        if not res.get('ok'):
            return fail('Error making the call for profile', body,
                        res.get('error') in AUTH_ERRORS)

        # dnd set reset and close slack
        if args.dnd:
            # Slack treats num_minutes=0 as "end the snooze". That is what
            # ssback (--reset) wants; for a status with no expiry, snooze
            # until midnight instead.
            snooze = args.minutes
            if not snooze and not args.reset:
                snooze = minutes_until_midnight()
            res, body = slack('dnd.setSnooze', token,
                              params={'num_minutes': snooze},
                              http_method='GET')
            if not res.get('ok'):
                return fail('Error making the call for snooze', body)

        if args.close:
            # The workflow quits Slack, waits WF_SECONDS, then reopens it.
            # With no expiry (0 minutes) it is left closed.
            text = ('Reopening in %dm' % args.minutes if args.minutes
                    else 'It will not be reopened automatically')
            out = variables(WF_CLOSE=1, WF_SECONDS=args.minutes * 60,
                            WF_MINUTES=args.minutes, WF_CLOSE_TEXT=text)

        if args.reset:
            res, body = slack('users.setPresence', token,
                              params={'presence': 'auto'})
            out = variables('arg', WF_RESET=1)
            if not res.get('ok'):
                return fail('Error making the call for presence', body)
    except Exception as e:  # network / HTTP errors
        return fail('Error talking to Slack', str(e))

    # for variable, print only that one, otherwise does not work.
    print(out)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
